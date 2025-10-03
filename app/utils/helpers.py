from datetime import datetime

def day_of_year(date_str: str) -> int:
    """
    Recebe 'YYYY-MM-DD' e retorna dia do ano (1..366)
    """
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return dt.timetuple().tm_yday
