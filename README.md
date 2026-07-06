# NBA Draft SQL Database

A Python data engineering project that builds a SQL-ready dataset of NBA Draft prospects from 2010–2026 by scraping Basketball Reference and Sports Reference.

The project automatically collects every drafted player, finds their college statistics, cleans inconsistencies between websites, and exports two CSV datasets that can be imported into PostgreSQL for sports analytics.

This project was built to strengthen my Python web scraping, data engineering, and SQL skills while creating a reusable database for NBA Draft analytics.

## Features:

- Scrapes every NBA Draft from 2010 – 2026
- Implements randomized delays and browser automation to reduce rate limiting while scraping Sports Reference

- Collects:
  - Player name
  - Draft year
  - Draft pick
  - College
  - Automatically locates each player's Sports Reference college page
  - Handles players with multiple URL suffixes (-1 through -5)
  - Matches schools between Basketball Reference and Sports Reference


- Scrapes:
  - Per Game statistics
  - Totals
  - Per 100 Possessions
  - Advanced statistics
  - Extracts player height and weight
  - Generates SQL-ready CSV datasets
  - Uses Playwright with randomized delays and a browser User-Agent to reduce rate limiting

## Technologies Used
  - Python
  - BeautifulSoup4
  - Requests
  - Playwright
  - Pandas
  - PostgreSQL (for database queries)


## Project Structure 
```
nba-draft-sql-database/
│
├── src/
│   └── main.py
│
├── draft_prospect_files/
│   ├── drafted_players_2010-2026.csv
│   └── nba_prospect_profiles.csv
│
├── screenshots/
│   ├── nba_draft_page_example.png
│   ├── player_page_example.png
│   ├── drafted_players_dataset_snippet.png
│   ├── nba_prospect_profiles_snippet.png
│   ├── SQLPractice.png
│   ├── school_draft_picks.png
│   ├── average_ppg_by_draft_range.png
│   ├── average_per_height_range.png
│   └── non_lottery_elite_per_draft_picks.png
│
├── requirements.txt
└── README.md
```

## Dataset

The project produces two datasets.

1. drafted_players_2010-2026.csv
- Contains basic draft information for every player selected from 2010–2026.

- Columns include:

  - Player ID
  - Player Name
  - Draft Year
  - Draft Pick
  - College

2. nba_prospect_profiles.csv

- Contains the complete prospect profile used for SQL analysis.

- Includes:

  - Height
  - Weight
  - Shooting percentages
  - Assists
  - Rebounds
  - Steals
  - Blocks
  - Offensive Rating
  - Defensive Rating
  - PER
  - True Shooting %
  - Usage %
  - Win Shares
  - and more.

## Example Screenshots

### NBA Draft Page
![nba_draft_page_example.png](screenshots%2Fnba_draft_page_example.png)

### Example Player Page
![player_page_example.png](screenshots%2Fplayer_page_example.png)

### Draft Dataset
![drafted_players_dataset_snippet.png](screenshots%2Fdrafted_players_dataset_snippet.png)

### Prospect Dataset
![nba_prospect_profiles_snippet.png](screenshots%2Fnba_prospect_profiles_snippet.png)

## Example SQL Queries
### School Producing the Most Draft Picks
![school_draft_picks.png](screenshots%2Fschool_draft_picks.png)

### Average Points Per Game by Draft Range
![average_ppg_by_draft_range.png](screenshots%2Faverage_ppg_by_draft_range.png)

### Average PER by Height Range
![average_per_height_range.png](screenshots%2Faverage_per_height_range.png)

### Non-Lottery Players with Elite PER
![non_lottery_elite_per_draft_picks.png](screenshots%2Fnon_lottery_elite_per_draft_picks.png)

### SQL Query Examples
![sql_query_examples.png](screenshots%2Fsql_query_examples.png)



## Running the Project

Install the required packages:
```
pip install -r requirements.txt
```
Run:
```
python src/main.py
```
The program will generate:
```
draft_prospect_files/
├── drafted_players_2010-2026.csv
└── nba_prospect_profiles.csv
```

## Future Improvements

- Store scraped data directly into PostgreSQL
- Add logging instead of print statements
- Resume scraping after interruption
- Export directly to SQL tables
- Add additional advanced college metrics
- Build interactive dashboards using SQL queries