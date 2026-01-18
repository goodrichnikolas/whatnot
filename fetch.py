"""
Fetches TCG information from optcgapi.com
"""
import requests
import pandas as pd
from pathlib import Path
from typing import List, Optional
import time


class CardFetcher:
    """Class to fetch One Piece TCG card data from optcgapi.com"""

    def __init__(self, base_url: str = 'https://optcgapi.com/api/sets/card/'):
        """
        Initialize the CardFetcher

        Args:
            base_url: Base URL for the API endpoint
        """
        self.base_url = base_url
        self.cards_data = []

    def fetch_card(self, card_id: str) -> Optional[List[dict]]:
        """
        Fetch data for a single card ID

        Args:
            card_id: Card ID to fetch (e.g., 'OP01-001')

        Returns:
            List of card variant dictionaries or None if error
        """
        try:
            url = f'{self.base_url}{card_id}/'
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching {card_id}: {e}")
            return None

    def fetch_cards(self, card_ids: List[str], delay: float = 0.5) -> pd.DataFrame:
        """
        Fetch data for multiple card IDs and return as DataFrame

        Args:
            card_ids: List of card IDs to fetch
            delay: Delay in seconds between requests to avoid rate limiting

        Returns:
            pandas DataFrame with all card data (one row per card variant)
        """
        self.cards_data = []

        for i, card_id in enumerate(card_ids, 1):
            print(f"Fetching {i}/{len(card_ids)}: {card_id}")
            card_variants = self.fetch_card(card_id)

            if card_variants:
                # Each card_id can have multiple variants (regular, parallel, etc.)
                for variant in card_variants:
                    self.cards_data.append(variant)
                print(f"  -> Found {len(card_variants)} variant(s)")
            else:
                print(f"  -> Failed to fetch")

            # Add delay to avoid rate limiting (except for last request)
            if i < len(card_ids):
                time.sleep(delay)

        return self.to_dataframe()

    def to_dataframe(self) -> pd.DataFrame:
        """
        Convert collected card data to pandas DataFrame

        Returns:
            pandas DataFrame with all card data
        """
        if not self.cards_data:
            print("No card data available")
            return pd.DataFrame()

        df = pd.DataFrame(self.cards_data)
        print(f"\nTotal cards in DataFrame: {len(df)}")
        return df

    def save_to_csv(self, df: pd.DataFrame, filename: str = 'cards.csv') -> str:
        """
        Save DataFrame to CSV file

        Args:
            df: DataFrame to save
            filename: Name of the CSV file

        Returns:
            Path to the saved file
        """
        # Create base_csv directory if it doesn't exist
        output_dir = Path('base_csv')
        output_dir.mkdir(exist_ok=True)

        filepath = output_dir / filename
        df.to_csv(filepath, index=False, encoding='utf-8')

        print(f"Data saved to {filepath}")
        return str(filepath)

    def display_summary(self, df: pd.DataFrame) -> None:
        """
        Display summary statistics of the fetched cards

        Args:
            df: DataFrame to summarize
        """
        if df.empty:
            print("No data to display")
            return

        print("\n" + "="*60)
        print("CARD DATA SUMMARY")
        print("="*60)
        print(f"Total cards: {len(df)}")
        print(f"\nColumns: {', '.join(df.columns)}")

        if 'card_type' in df.columns:
            print(f"\nCard Types:")
            print(df['card_type'].value_counts().to_string())

        if 'rarity' in df.columns:
            print(f"\nRarities:")
            print(df['rarity'].value_counts().to_string())

        if 'market_price' in df.columns:
            print(f"\nPrice Statistics:")
            print(f"  Average Market Price: ${df['market_price'].mean():.2f}")
            print(f"  Min Market Price: ${df['market_price'].min():.2f}")
            print(f"  Max Market Price: ${df['market_price'].max():.2f}")


if __name__ == "__main__":
    # Example usage
    card_ids = ['OP01-001', 'OP01-002', 'OP01-003']

    # Create fetcher instance
    fetcher = CardFetcher()

    # Fetch cards and get DataFrame
    df = fetcher.fetch_cards(card_ids)

    # Display summary
    fetcher.display_summary(df)

    # Save to CSV
    if not df.empty:
        fetcher.save_to_csv(df, 'one_piece_cards.csv')

        # Show first few rows
        print("\nFirst few rows:")
        print(df.head())