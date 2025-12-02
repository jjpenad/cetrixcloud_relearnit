"""
Terms generator module.
Generates Terms records based on user requirements.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict
import calendar


class TermsGenerator:
    """Generates Terms records."""
    
    SEASONS = ['Spring', 'Summer', 'Fall', 'Winter']
    SEASON_MONTHS = {
        'Spring': [3, 4, 5],  # March, April, May
        'Summer': [6, 7, 8],  # June, July, August
        'Fall': [9, 10, 11],   # September, October, November
        'Winter': [12, 1, 2]  # December, January, February
    }
    
    def generate(self, config: Dict) -> pd.DataFrame:
        """
        Generate Terms records based on configuration.
        
        Args:
            config: Dictionary with generation parameters:
                - generation_type: "Weekly" or "Season"
                - week_start: "Monday" or "Sunday" (only for Weekly)
                - terms_per_season: int (1-4)
                - start_date: datetime
                - end_date: datetime
        
        Returns:
            DataFrame with generated Terms records
        """
        if config['generation_type'] == "Weekly":
            return self._generate_weekly(config)
        else:
            return self._generate_by_season(config)
    
    def _generate_weekly(self, config: Dict) -> pd.DataFrame:
        """Generate weekly terms."""
        start_date = config['start_date']
        end_date = config['end_date']
        week_start = config['week_start']
        terms_per_season = config.get('terms_per_season', 2)  # Default to 2 if not provided
        
        records = []
        current_date = start_date
        
        # Determine week start day
        week_start_day = 0 if week_start == "Monday" else 6  # 0=Monday, 6=Sunday
        
        # Track weeks per season to determine term number
        season_weeks = {}  # {season_year: [list of week numbers]}
        
        while current_date <= end_date:
            # Find the start of the week
            days_since_week_start = (current_date.weekday() - week_start_day) % 7
            week_start_date = current_date - timedelta(days=days_since_week_start)
            
            # Find the end of the week
            week_end_date = week_start_date + timedelta(days=6)
            
            # Skip if week start is before our start date
            if week_end_date < start_date:
                current_date = week_end_date + timedelta(days=1)
                continue
            
            # Skip if week start is after our end date
            if week_start_date > end_date:
                break
            
            # Adjust dates to be within range
            actual_start = max(week_start_date, start_date)
            actual_end = min(week_end_date, end_date)
            
            # Get season and year
            season = self._get_season(week_start_date)
            year = week_start_date.year
            
            # Get week number of the year
            week_number = self._get_week_number(week_start_date, week_start_day)
            
            # Generate term code: {Season}{Year}-{Week of the year}
            # Example: Spring2024-15
            term_code = f"{season}{year}-{week_number}"
            
            # Determine term number based on position within season
            # First half of season = Term 1, second half = Term 2, etc.
            term_number = self._get_term_number_for_week(season, year, week_number, terms_per_season, week_start_day)
            
            record = {
                'Term Name': f"{season} {year} Week {week_number}",
                'Term Code': term_code,
                'Term Year': year,
                'Season': season,
                'Term Number': term_number,
                'Week': week_number,
                'Start Date': actual_start.strftime("%d/%m/%Y"),
                'End Date': actual_end.strftime("%d/%m/%Y"),
                'Is Default Term': '',
                'Term Order': ''
            }
            records.append(record)
            
            # Move to next week
            current_date = week_end_date + timedelta(days=1)
        
        return pd.DataFrame(records)
    
    def _generate_by_season(self, config: Dict) -> pd.DataFrame:
        """Generate terms by season and term number."""
        start_date = config['start_date']
        end_date = config['end_date']
        terms_per_season = config['terms_per_season']
        
        # Ensure dates are datetime objects for comparison
        if isinstance(start_date, datetime):
            start_date_dt = start_date
        else:
            start_date_dt = datetime.combine(start_date, datetime.min.time())
        
        if isinstance(end_date, datetime):
            end_date_dt = end_date
        else:
            end_date_dt = datetime.combine(end_date, datetime.min.time())
        
        records = []
        
        # Generate for each year in the range
        current_year = start_date_dt.year
        end_year = end_date_dt.year
        
        for year in range(current_year, end_year + 1):
            for season in self.SEASONS:
                # Get season months
                season_months = self.SEASON_MONTHS[season]
                
                # Find season start and end dates
                season_start = self._get_season_start(year, season)
                season_end = self._get_season_end(year, season)
                
                # Skip if season is outside our date range
                if season_end < start_date_dt or season_start > end_date_dt:
                    continue
                
                # Adjust to actual date range
                actual_season_start = max(season_start, start_date_dt)
                actual_season_end = min(season_end, end_date_dt)
                
                # Calculate season duration
                season_duration = (actual_season_end - actual_season_start).days + 1
                
                # Split season into equal parts
                # Each term gets approximately equal duration
                term_duration = season_duration // terms_per_season
                remainder = season_duration % terms_per_season
                
                # Generate terms for this season
                current_date = actual_season_start
                
                for term_idx in range(terms_per_season):
                    term_num = term_idx + 1
                    term_name = f"Term {term_num}"
                    
                    # Calculate term dates - split season equally
                    # First 'remainder' terms get one extra day if there's a remainder
                    if term_idx < remainder:
                        days_for_this_term = term_duration + 1
                    else:
                        days_for_this_term = term_duration
                    
                    term_start = current_date
                    term_end = current_date + timedelta(days=days_for_this_term - 1)
                    
                    # Move to next term start
                    current_date = term_end + timedelta(days=1)
                    
                    # Ensure last term ends at season end
                    if term_idx == terms_per_season - 1:
                        term_end = actual_season_end
                    
                    # Skip if term is outside our date range
                    if term_end < start_date_dt or term_start > end_date_dt:
                        continue
                    
                    # Adjust term dates to be within range
                    term_start = max(term_start, start_date_dt)
                    term_end = min(term_end, end_date_dt)
                    
                    # Generate term code: {Season}{Year}-Term{Term 1 or 2}
                    term_code = f"{season}{year}-Term{term_num}"
                    
                    record = {
                        'Term Name': f"{season} {year} {term_name}",
                        'Term Code': term_code,
                        'Term Year': year,
                        'Season': season,
                        'Term Number': term_name,
                        'Start Date': term_start.strftime("%d/%m/%Y"),
                        'End Date': term_end.strftime("%d/%m/%Y"),
                        'Term Order': term_num
                    }
                    records.append(record)
        
        return pd.DataFrame(records)
    
    def _get_season(self, date: datetime) -> str:
        """Get season for a given date."""
        month = date.month
        for season, months in self.SEASON_MONTHS.items():
            if month in months:
                return season
        return 'Spring'  # Default
    
    def _get_season_start(self, year: int, season: str) -> datetime:
        """Get the start date of a season."""
        months = self.SEASON_MONTHS[season]
        first_month = months[0]
        
        # Handle winter (spans year boundary)
        if season == 'Winter' and first_month == 12:
            return datetime(year - 1, 12, 1)
        else:
            return datetime(year, first_month, 1)
    
    def _get_season_end(self, year: int, season: str) -> datetime:
        """Get the end date of a season."""
        months = self.SEASON_MONTHS[season]
        last_month = months[-1]
        
        # Get last day of the month
        if last_month == 12:
            last_day = 31
        else:
            last_day = calendar.monthrange(year, last_month)[1]
        
        return datetime(year, last_month, last_day)
    
    def _get_term_number_for_week(self, season: str, year: int, week_number: int, terms_per_season: int, week_start_day: int) -> str:
        """Determine term number for a week based on its position within the season."""
        # Get season start and end dates
        season_start = self._get_season_start(year, season)
        season_end = self._get_season_end(year, season)
        
        # Ensure datetime objects for week number calculation
        if not isinstance(season_start, datetime):
            season_start = datetime.combine(season_start, datetime.min.time())
        if not isinstance(season_end, datetime):
            season_end = datetime.combine(season_end, datetime.min.time())
        
        # Find the first and last week numbers in this season
        first_week = self._get_week_number(season_start, week_start_day)
        last_week = self._get_week_number(season_end, week_start_day)
        
        # Calculate total weeks in season
        total_weeks_in_season = last_week - first_week + 1
        
        # Calculate which term this week belongs to
        # Week position within season (0-based)
        week_position_in_season = week_number - first_week
        
        # Calculate weeks per term (may have remainder)
        weeks_per_term = total_weeks_in_season / terms_per_season
        
        # Determine term number (1-based) - split season evenly
        # First weeks_per_term weeks = Term 1, next weeks_per_term = Term 2, etc.
        term_num = int(week_position_in_season / weeks_per_term) + 1
        term_num = min(term_num, terms_per_season)  # Cap at max terms
        term_num = max(1, term_num)  # Ensure at least Term 1
        
        return f"Term {term_num}"
    
    def _get_week_number(self, date: datetime, week_start_day: int) -> int:
        """Get week number of the year."""
        if week_start_day == 0:  # Monday (ISO week)
            # ISO week: week starts on Monday, first week contains Jan 4
            return date.isocalendar()[1]
        else:  # Sunday
            # For Sunday start: Week 1 starts on Jan 1 (or first Sunday of year)
            jan_1 = datetime(date.year, 1, 1)
            # Find first Sunday of the year
            days_to_first_sunday = (6 - jan_1.weekday()) % 7
            first_sunday = jan_1 + timedelta(days=days_to_first_sunday)
            
            if date < first_sunday:
                # Before first Sunday, week 1 starts on Jan 1
                days_offset = (date - jan_1).days
                week_num = (days_offset // 7) + 1
            else:
                # After first Sunday, calculate from first Sunday
                days_offset = (date - first_sunday).days
                week_num = (days_offset // 7) + 1
            return week_num

