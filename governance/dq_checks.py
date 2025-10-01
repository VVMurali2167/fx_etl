def check_missing(df):
    return df.isnull().sum()

def check_negative(df):
    return df[df['rate'] <= 0]

def check_duplicates(df):
    return df[df.duplicated(subset=['source_id','base_currency','target_currency','rate_date'])]
