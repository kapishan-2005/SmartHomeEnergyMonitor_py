def calculate_daily_kwh(wattage, hours_per_day):
    
    return (wattage / 1000) * hours_per_day


def calculate_weekly_kwh(daily_kwh):

    return daily_kwh * 7


def calculate_monthly_kwh(daily_kwh):
   
    return daily_kwh * 30


def calculate_daily_cost(daily_kwh, price_per_kwh):
   
    return daily_kwh * price_per_kwh


def calculate_weekly_cost(daily_kwh, price_per_kwh):
  
    weekly_kwh = calculate_weekly_kwh(daily_kwh)
    return weekly_kwh * price_per_kwh


def calculate_monthly_cost(daily_kwh, price_per_kwh):
 
    monthly_kwh = calculate_monthly_kwh(daily_kwh)
    return monthly_kwh * price_per_kwh


def is_high_usage(daily_kwh, threshold_kwh):
 
    return daily_kwh > threshold_kwh