BLUESTOCK MUTUAL FUND ANALYSIS

DATA DICTIONARY

1. Project Overview

This project analyzes mutual fund data using Python, Pandas, SQL and SQLite.

The database contains fund details, NAV history, investor transactions, scheme performance, AUM information and other supporting datasets.

The database name is bluestock_mf.db.

2. Database Schema

The database contains 11 tables:

Dimension Tables

dim_fund

dim_date

Fact Tables
3. fact_nav
4. fact_transactions
5. fact_performance
6. fact_aum

Additional Dataset Tables
7. 04_monthly_sip_inflows
8. 05_category_inflows
9. 06_industry_folio_count
10. 09_portfolio_holdings
11. 10_benchmark_indices

3. Dimension Tables

3.1 dim_fund

Stores mutual fund scheme information.

Column Name

Data Type

Description

amfi_code

INTEGER

Unique AMFI scheme code (Primary Key)

fund_house

TEXT

Mutual fund company name

scheme_name

TEXT

Name of the mutual fund scheme

category

TEXT

Fund category

sub_category

TEXT

Fund sub-category

plan

TEXT

Direct or Regular plan

launch_date

DATE

Scheme launch date

benchmark

TEXT

Benchmark index

expense_ratio_pct

REAL

Expense ratio percentage

exit_load_pct

REAL

Exit load percentage

min_sip_amount

REAL

Minimum SIP investment

min_lumpsum_amount

REAL

Minimum lump sum investment

fund_manager

TEXT

Fund manager name

risk_category

TEXT

Risk classification

sebi_category_code

TEXT

SEBI category code

3.2 dim_date

Stores date-related information.

Column Name

Data Type

Description

date_key

DATE

Unique date (Primary Key)

year

INTEGER

Calendar year

month

INTEGER

Month number

day

INTEGER

Day of month

quarter

INTEGER

Calendar quarter

4. Fact Tables

4.1 fact_nav

Stores historical Net Asset Value information.

Column Name

Data Type

Description

amfi_code

INTEGER

Mutual fund scheme code (Foreign Key)

date_key

DATE

NAV date (Foreign Key)

nav

REAL

Net Asset Value

Primary Key: amfi_code + date_key

4.2 fact_transactions

Stores investor transaction information.

Column Name

Data Type

Description

transaction_key

INTEGER

Unique transaction ID (Primary Key)

investor_id

TEXT

Unique investor identifier

amfi_code

INTEGER

Mutual fund scheme code (Foreign Key)

date_key

DATE

Transaction date (Foreign Key)

transaction_type

TEXT

SIP, Lumpsum or Redemption

amount_inr

REAL

Transaction amount in INR

state

TEXT

Investor state

city

TEXT

Investor city

city_tier

TEXT

City classification

age_group

TEXT

Investor age group

gender

TEXT

Investor gender

annual_income_lakh

REAL

Annual income in lakhs

payment_mode

TEXT

Payment method

kyc_status

TEXT

KYC verification status

4.3 fact_performance

Stores mutual fund performance metrics.

Column Name

Data Type

Description

amfi_code

INTEGER

Mutual fund scheme code (Primary Key and Foreign Key)

return_1yr_pct

REAL

One-year return

return_3yr_pct

REAL

Three-year return

return_5yr_pct

REAL

Five-year return

benchmark_3yr_pct

REAL

Three-year benchmark return

alpha

REAL

Excess return relative to benchmark

beta

REAL

Market sensitivity

sharpe_ratio

REAL

Risk-adjusted return measure

sortino_ratio

REAL

Downside risk-adjusted return measure

std_dev_ann_pct

REAL

Annualized standard deviation

max_drawdown_pct

REAL

Maximum portfolio decline

aum_crore

REAL

Assets under management in crore

expense_ratio_pct

REAL

Expense ratio percentage

morningstar_rating

REAL

Morningstar rating

risk_grade

TEXT

Risk classification

expense_ratio_flag

TEXT/INTEGER

Expense ratio validation flag

4.4 fact_aum

Stores Assets Under Management information by fund house.

Column Name

Data Type

Description

date_key

DATE

AUM reporting date (Foreign Key)

fund_house

TEXT

Mutual fund company

aum_lakh_crore

REAL

AUM in lakh crore

aum_crore

REAL

AUM in crore

num_schemes

INTEGER

Number of schemes

Primary Key: date_key + fund_house

5. Additional Dataset Tables

5.1 04_monthly_sip_inflows

Stores monthly Systematic Investment Plan information.

Column Name

Description

month

Reporting month

sip_inflow_crore

Monthly SIP inflow in crore

active_sip_accounts_crore

Active SIP accounts

new_sip_accounts_lakh

New SIP accounts in lakh

sip_aum_lakh_crore

SIP AUM in lakh crore

yoy_growth_pct

Year-on-year growth percentage

5.2 05_category_inflows

Stores monthly investment inflows by mutual fund category.

Column Name

Description

month

Reporting month

category

Mutual fund category

net_inflow_crore

Net inflow in crore

5.3 06_industry_folio_count

Stores industry-level mutual fund folio information.

Column Name

Description

month

Reporting month

total_folios_crore

Total folios

equity_folios_crore

Equity folios

debt_folios_crore

Debt folios

hybrid_folios_crore

Hybrid folios

others_folios_crore

Other folios

5.4 09_portfolio_holdings

Stores mutual fund portfolio holdings information.

Column Name

Description

amfi_code

Mutual fund scheme code

stock_symbol

Stock exchange symbol

stock_name

Company name

sector

Industry sector

weight_pct

Portfolio allocation percentage

market_value_cr

Market value in crore

current_price_inr

Current stock price

portfolio_date

Portfolio reporting date

5.5 10_benchmark_indices

Stores benchmark index historical information.

Column Name

Description

date

Benchmark date

index_name

Benchmark index name

close_value

Index closing value

6. Primary Keys and Foreign Keys

Table

Primary Key

Foreign Key

dim_fund

amfi_code

None

dim_date

date_key

None

fact_nav

amfi_code, date_key

amfi_code, date_key

fact_transactions

transaction_key

amfi_code, date_key

fact_performance

amfi_code

amfi_code

fact_aum

date_key, fund_house

date_key

7. Data Cleaning Rules

The following data cleaning operations were performed:

Converted date columns into standard date format.

Removed duplicate records.

Converted NAV values into numeric format.

Forward-filled missing NAV values within each scheme.

Removed NAV records with zero or negative values.

Converted transaction amounts into numeric format.

Removed transactions with zero or negative amounts.

Standardized transaction types.

Standardized KYC status values.

Converted scheme performance metrics into numeric format.

Added expense ratio validation flags.

Removed duplicate rows from the datasets.

8. Database Information

Description

Value

Database Name

bluestock_mf.db

Database Type

SQLite

Programming Language

Python

Data Processing

Pandas

SQL Interface

SQLite

Database Loading

Pandas to_sql

9. Database Verification

The following records were successfully loaded:

Table Name

Number of Records

dim_fund

40

dim_date

1297

fact_nav

46000

fact_transactions

32778

fact_performance

40

fact_aum

90

04_monthly_sip_inflows

48

05_category_inflows

144

06_industry_folio_count

21

09_portfolio_holdings

322

10_benchmark_indices

8050

All 11 database tables were created and their row counts were verified successfully.

10. Conclusion

The data dictionary documents the structure, columns, data types and relationships of the Mutual Fund Analysis database.

The cleaned datasets were successfully loaded into SQLite using Python. The database supports analytical queries related to fund performance, investor transactions, NAV trends, SIP inflows, portfolio holdings and benchmark comparisons.