import camelot
import pandas as pd
import numpy as np
from datetime import datetime
from common_functions import parse_line_args


def main():
    args = parse_line_args()
    order_date = datetime.strptime(args.order_date.strip(), '%Y-%m-%d')
    year = str(order_date.year)
    month = str(order_date.month).rjust(2, "0")
    account = args.account.strip()
    base = args.base_folder.strip()
    output = args.output_path.strip()

    if account == 'boa_unlimited':
        day = '10'
    elif account == "boa_customized":
        day = '17'
    else:
        raise ValueError('Account needs to be "boa_unlimited" or "boa_customized"')

    file = base + args.input_path.strip() + account + '/eStmt_' + year + '-' + month + '-' + day + '.pdf'
    tables = camelot.read_pdf(file, flavor='stream', pages='all')
    df = None

    for i in range(len(tables)):
        search_df = tables[i].df
        if len(search_df.index[search_df[0] == 'Transactions']) > 0:
            df = search_df
            break
    if df is None:
        raise RuntimeError('Transactions table not found in PDF')

    df.columns = ['transaction_date', 'posting_date', 'description', 'ref#', 'account', 'amount', 'total']
    df['year'] = year

    payments_start = df.index[df['description'] == 'Payments and Other Credits'][0]
    payments_end = df.index[df['description'] == 'TOTAL PAYMENTS AND OTHER CREDITS FOR THIS PERIOD'][0]
    payments = df.iloc[payments_start+1:payments_end].copy()
    payments['amount'] = payments['amount'].replace('', np.nan).bfill()
    payments = transform_date_columns(payments, year, month)
    payments.to_csv(base + output + '/payments/' + account + year + month + '.csv')

    transactions_start = df.index[df['description'] == 'Purchases and Adjustments'][0]
    transactions_end = df.index[df['description'] == 'TOTAL PURCHASES AND ADJUSTMENTS FOR THIS PERIOD'][0]
    transactions = df.iloc[transactions_start+1:transactions_end].copy()
    transactions = transform_date_columns(transactions, year, month)
    transactions.to_csv(base + output + '/transactions/' + account + year + month + '.csv')

    if len(df.index[df['description'] == 'Fees']) > 0:
        fees_start = df.index[df['description'] == 'Fees'][0]
        fees_end = df.index[df['description'] == 'TOTAL FEES FOR THIS PERIOD'][0]
        fees = df.iloc[fees_start+1:fees_end, [0, 1, 2, 4, 5, 6, 7]].copy()
        fees = transform_date_columns(fees, year, month)
    else:
        fees_start = 0
        fees_end = 0
        fees = df.iloc[fees_start+1:fees_end, [0, 1, 2, 4, 5, 6, 7]].copy().set_index('transaction_date')
    fees.to_csv(base + output + '/fees/' + account + year + month + '.csv')

    interest_start = df.index[df['description'] == 'Interest Charged'][0]
    interest_end = df.index[df['description'] == 'TOTAL INTEREST CHARGED FOR THIS PERIOD'][0]
    interest = df.iloc[interest_start+1:interest_end, [0, 1, 2, 5, 6, 7]].copy()
    interest = transform_date_columns(interest, year, month)
    interest.to_csv(base + output + '/interest/' + account + year + month + '.csv')

    
def transform_date_columns(df_in, year, month):
    df = df_in.copy()
    df[['month', 'day']] = df['transaction_date'].str.split('/', expand=True)
    df['transaction_date'] = pd.to_datetime(df[['year', 'month', 'day']])
    df[['month', 'day']] = df['posting_date'].str.split('/', expand=True)
    df['posting_date'] = pd.to_datetime(df[['year', 'month', 'day']])
    df = (df.iloc[:, :-4]
              .set_index('transaction_date')
              .replace('', np.nan)
              .dropna()
            )
    df['statement_year'] = year
    df['statement_month'] = month
    return df


if __name__ == "__main__":
    main()
