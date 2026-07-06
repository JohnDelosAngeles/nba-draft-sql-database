import requests
from bs4 import BeautifulSoup, Comment
import pandas as pd
import time
import random
import os
from playwright.sync_api import sync_playwright
print("Current working directory:", os.getcwd())
'''
Steps:
1. Create Dataframe with columns being: player id, Player name, Draft year, draft pick, and college
2. Get URL
3. Scrape 2026 NBA Draft and fill in the DateFrame
4. Iterate from 2010-2026
'''


def normalize_school(name):
    mapping = {
        "St. John's (NY)": "St. John's",
        "Iowa St.": "Iowa State",
        "Ohio St.": "Ohio State",
        "South Fla.": "South Florida",
        "Florida St.": "Florida State"
    }
    return mapping.get(name, name)


flag = True
if flag:
    players = []
    START_YEAR = 2010
    END_YEAR = 2026
    num = 1
    for season in range(START_YEAR, END_YEAR + 1):

        url = f"https://www.basketball-reference.com/draft/NBA_{season}.html"

        response = requests.get(url)

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            table = soup.find(name='table', id='stats')

            if table:
                rows = table.find_all("tr")
                player_id = 1

                for row in rows[2:]:
                    # Get player name
                    player_cell = row.find("td", {"data-stat": "player"})

                    # if there is no player name in the row, continue
                    if player_cell is None or player_cell.get_text(strip=True) == "":
                        continue

                    player_name = row.find("td", {"data-stat": "player"}).text
                    draft_year = season
                    draft_pick = row.find("td", {"data-stat": "pick_overall"}).text
                    college = row.find("td", {"data-stat": "college_name"}).text

                    players.append(
                        {
                            "player_id": player_id,
                            "player_name": player_name,
                            "draft_year": draft_year,
                            "draft_pick": draft_pick,
                            "college": college
                        }
                    )
                    player_id += 1
            else:
                print("table not found")
        time.sleep(3)
        print(f"Successfully scrapped the {draft_year} draft")
        num += 1
    df = pd.DataFrame(players)
    print(df.tail(5))
    os.makedirs("draft_prospect_files", exist_ok=True)
    df.to_csv("draft_prospect_files/drafted_players_2010-2026.csv", index=False)
# now that we have the dataframe, we need to scrap each player and add player data
'''Steps
1. Get the player url
2. Scrap the Per Game table and collect variables for (FG%, 3P%, 2P%, eFG%, FT%, A/TRatio, PF, PTS, REB, AST, STL, BLK)
3. Scrap the Totals table and collect variables for (G, MP, totPts, totRbs, totAst, totStl, totBlk, totTov, totPf)
4. Scrap the Per 100 table and collect variables for (PtsPer100, AstPer100, TrbPer100, ORtg, DRtg) 
5. Scrap the Advanced table and collect variables for (PER, TS%, 3PAr, FTr, PProd, USG%, AST%, TOV%, OBPM, DBPM, BPM,
    WS, WS/40)
6. Append the variables into the column values for each row
7. Save DF to csv file
'''
df = pd.read_csv("draft_prospect_files/drafted_players_2010-2026.csv")
expanded_players = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    # Create User-Agent
    context = browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/138.0.0.0 Safari/537.36"
        ),
        viewport={"width": 1920, "height": 1080}
    )
    page = context.new_page()

    for row in df.itertuples():
        '''if row.Index < 22:
            continue'''
        try:
            player_id = row.player_id
            player_name = row.player_name
            draft_year = row.draft_year
            draft_pick = row.draft_pick
            college = row.college

            player_name = player_name.replace(" ", "-").lower()
            if player_name.endswith("."):
                player_name = player_name.replace(".", "")
            player_found = False
            for suffix in range(1, 6):
                time.sleep(random.uniform(4, 7))
                try:
                    response = page.goto(f'https://www.sports-reference.com/cbb/players/{player_name}-{suffix}.html',
                                         wait_until="domcontentloaded")
                except Exception as e:
                    print(f"Error: page could not be loaded: {e}")
                    continue

                if response.status == 404:
                    print(f"College page not found. {player_name} must have played oversees.")
                    # page.wait_for_selector('table#players_per_poss')
                html = page.content()

                # print(f"Player name: {player_name}")
                '''url = f'https://www.sports-reference.com/cbb/players/{player_name}-1.html'
            
                response = requests.get(url)
                print(f"response: {response}")
                if response.status_code == 200:'''
                soup = BeautifulSoup(html, "html.parser")
                table = soup.find(name="table", id="players_per_game")
                if table is None:
                    continue
                print(f"Scraping stats for {player_name} (Pick {draft_pick})..")

                if table:
                    print(f"Per game table found")
                    tbody = table.find("tbody")
                    if tbody is None:
                        continue
                    rows = tbody.find_all("tr")
                    final_row = rows[-1]

                    # if college team is the same as the drafted player in the dataset, continue
                    team = final_row.find("td", {"data-stat": "team_name_abbr"}).text

                    if normalize_school(college) != normalize_school(team):
                        continue

                    player_found = True
                    fg_pct = final_row.find("td", {"data-stat": "fg_pct"}).text
                    three_pct = final_row.find("td", {"data-stat": "fg3_pct"}).text
                    two_pct = final_row.find("td", {"data-stat": "fg2_pct"}).text
                    eFG_pct = final_row.find("td", {"data-stat": "efg_pct"}).text
                    ft_pct = final_row.find("td", {"data-stat": "ft_pct"}).text
                    apg = final_row.find("td", {"data-stat": "ast_per_g"}).text
                    tpg = final_row.find("td", {"data-stat": "tov_per_g"}).text
                    if float(tpg) == 0:
                        a_tRatio = None
                    else:
                        a_tRatio = float(apg) / float(tpg)
                    pfpg = final_row.find("td", {"data-stat": "pf_per_g"}).text
                    ppg = final_row.find("td", {"data-stat": "pts_per_g"}).text
                    rpg = final_row.find("td", {"data-stat": "trb_per_g"}).text
                    spg = final_row.find("td", {"data-stat": "stl_per_g"}).text
                    bpg = final_row.find("td", {"data-stat": "blk_per_g"}).text

                else:
                    print("Per game table not found")

                table = soup.find(name="table", id="players_totals")
                if table:
                    print("Totals table found")
                    rows = table.find_all("tr")
                    final_row = rows[-1]

                    games_played = final_row.find("td", {"data-stat": "games"}).text  # might cause an error
                    minutes_played = final_row.find("td", {"data-stat": "mp"}).text

                else:
                    print("Totals table not found")

                    '''for table in soup.find_all("table"):
                        print(table.get("id"))'''

                # we need to scrap the tables here on after dynamically

                # soup = BeautifulSoup(html, 'html.parser')
                table = soup.find(name="table", id="players_per_poss")

                if table:
                    print("Per 100 poss table found")
                    rows = table.find_all("tr")
                    final_row = rows[-1]

                    off_rtg = final_row.find("td", {"data-stat": "off_rtg"}).text
                    def_rtg = final_row.find("td", {"data-stat": "def_rtg"}).text
                    pts_per_100 = final_row.find("td", {"data-stat": "pts_per_poss"}).text
                    reb_per_100 = final_row.find("td", {"data-stat": "trb_per_poss"}).text
                    ast_per_100 = final_row.find("td", {"data-stat": "ast_per_poss"}).text
                else:
                    print("Per 100 poss table not found")

                # soup = BeautifulSoup(html, 'html.parser')
                table = soup.find(name="table", id="players_advanced")

                if table:
                    print("Advanced stats table found")
                    rows = table.find_all("tr")
                    final_row = rows[-1]

                    per = final_row.find("td", {"data-stat": "per"}).text
                    ts_pct = final_row.find("td", {"data-stat": "ts_pct"}).text
                    threePAr = final_row.find("td", {"data-stat": "fg3a_per_fga_pct"}).text
                    ftAr = final_row.find("td", {"data-stat": "fta_per_fga_pct"}).text
                    pprod = final_row.find("td", {"data-stat": "pprod"}).text
                    usg_pct = final_row.find("td", {"data-stat": "usg_pct"}).text
                    ast_pct = final_row.find("td", {"data-stat": "ast_pct"}).text
                    tov_pct = final_row.find("td", {"data-stat": "tov_pct"}).text
                    # obpm = final_row.find("td", {"data-stat": "obpm"}).text
                    # dbpm = final_row.find("td", {"data-stat": "dbpm"}).text
                    # bpm = final_row.find("td", {"data-stat": "bpm"}).text
                    off_ws = final_row.find("td", {"data-stat": "ows"}).text
                    def_ws = final_row.find("td", {"data-stat": "dws"}).text
                    ws = final_row.find("td", {"data-stat": "ws"}).text
                    ws_per_40 = final_row.find("td", {"data-stat": "ws_per_40"}).text

                height = None
                weight = None
                meta = soup.find("div", id="meta")

                for p in meta.find_all("p"):
                    spans = p.find_all("span")

                    if len(spans) >= 2 and "lb" in spans[1].text:
                        height = spans[0].text
                        weight = spans[1].text.replace("lb", "")
                        break

                if height:
                    feet, inches = height.split("-")
                    height_inches = int(feet) * 12 + int(inches)
                else:
                    height_inches = None
                break

            if not player_found:
                print(f"Could not find correct page for: {player_name}")
                continue
            # Now we have all the stats we need, lets append them into the dataFrame
            expanded_players.append(
                {
                    "player_id": player_id,
                    "player_name": player_name,
                    "height": height_inches,
                    "weight": weight,
                    "college": college,
                    "draft_pick": draft_pick,
                    "draft_year": draft_year,
                    "fg%": fg_pct,
                    "3p%": three_pct,
                    "2p%": two_pct,
                    "efg%": eFG_pct,
                    "ft%": ft_pct,
                    "a/t_ratio": str(a_tRatio),
                    "pf": pfpg,
                    "ppg": ppg,
                    "rpg": rpg,
                    "apg": apg,
                    "spg": spg,
                    "bpg": bpg,
                    "games_played": games_played,
                    "minutes_played": minutes_played,
                    "pts_per_100": pts_per_100,
                    "reb_per_100": reb_per_100,
                    "ast_per_100": ast_per_100,
                    "off_rtg": off_rtg,
                    "def_rtg": def_rtg,
                    "per": per,
                    "ts%": ts_pct,
                    "3par": threePAr,
                    "ftar": ftAr,
                    "pprod": pprod,
                    "usg%": usg_pct,
                    "ast_pct": ast_pct,
                    "tov_pct": tov_pct,
                    # "obpm": obpm,
                    # "dbpm": dbpm,
                    # "bpm": bpm,
                    "off_ws": off_ws,
                    "def_ws": def_ws,
                    "ws": ws,
                    "ws_per_40": ws_per_40
                }
            )
            time.sleep(random.uniform(3, 6))
        except Exception as e:
            print(f"Error on {player_name}: {e}")
            print(f"It looks like {player_name} has not played college basketball in the US")
            continue

expanded_df = pd.DataFrame(expanded_players)
expanded_df.to_csv("draft_prospect_files/nba_prospect_profiles.csv", index=False)
