"""
Main script to generate whatnot CSV for card uploads
"""
import pandas as pd
from pathlib import Path
from oplist import card_list
from fetch import CardFetcher
import time
from datetime import datetime


class WhatnotCSVGenerator:
    """Generate whatnot CSV from card list"""

    def __init__(
        self,
        starting_number: int = 1,
        category: str = "One Piece Cards",
        sub_category: str = "Trading Card Games",
        shipping_profile: str = "0-1 oz",
        offerable: bool = True,
        quantity: int = 1,
        listing_type: str = "Auction",
        price: int = 1,
        hazmat: str = "Not Hazmat",
        condition: str = "Near Mint"
    ):
        """
        Initialize the CSV generator with configurable settings

        Args:
            starting_number: Starting number for incremental counter (e.g., 1 for 0001)
            category: Category for all listings
            sub_category: Sub category for all listings
            shipping_profile: Shipping profile to use
            offerable: Whether items are offerable (True/False)
            quantity: Quantity per item
            listing_type: Type of listing (e.g., "Auction")
            price: Starting price
            hazmat: Hazmat status
            condition: Item condition
        """
        self.starting_number = starting_number
        self.category = category
        self.sub_category = sub_category
        self.shipping_profile = shipping_profile
        self.offerable = "TRUE" if offerable else "FALSE"
        self.quantity = quantity
        self.listing_type = listing_type
        self.price = price
        self.hazmat = hazmat
        self.condition = condition
        self.fetcher = CardFetcher()

    def format_incremental_number(self, number: int) -> str:
        """Format number as 4-digit string with leading zeros"""
        return str(number).zfill(4)

    def generate_csv(self, card_ids: list, delay: float = 0.5) -> pd.DataFrame:
        """
        Generate whatnot CSV from list of card IDs

        Args:
            card_ids: List of card IDs (e.g., ['OP08-030', 'OP08-114', ...])
            delay: Delay between API requests to avoid rate limiting

        Returns:
            DataFrame with whatnot CSV format
        """
        rows = []

        for idx, card_id in enumerate(card_ids, start=self.starting_number):
            print(f"\nProcessing {idx}/{self.starting_number + len(card_ids) - 1}: {card_id}")

            # Fetch card data from API
            card_data = self.fetcher.fetch_card(card_id)

            if not card_data:
                print(f"  ⚠ Failed to fetch {card_id}, skipping...")
                continue

            # Take first variant (usually the standard version)
            card = card_data[0]

            # Extract card information
            card_name = card.get('card_name', 'Unknown Card')
            description = card.get('card_text', '')[:90]  # Limit to first 90 characters
            image_url = card.get('card_image', '')
            market_price = card.get('market_price', '')

            # Format incremental number
            incremental_num = self.format_incremental_number(idx)

            # Create title: {card_name} {card_id}
            title = f"{card_name} {card_id}"

            # Create row for this card
            row = {
                'Category': self.category,
                'Sub Category': self.sub_category,
                'Title': title,
                'Description': description,
                'Quantity': self.quantity,
                'Type': self.listing_type,
                'Price': self.price,
                'Shipping Profile': self.shipping_profile,
                'Offerable': self.offerable,
                'Hazmat': self.hazmat,
                'Condition': self.condition,
                'Cost Per Item': market_price,  # Use market price from API
                'SKU': incremental_num,  # Use the incremental number (0001, 0002, etc.)
                'Image URL 1': image_url,
                'Image URL 2': '',
                'Image URL 3': '',
                'Image URL 4': '',
                'Image URL 5': '',
                'Image URL 6': '',
                'Image URL 7': '',
                'Image URL 8': ''
            }

            rows.append(row)
            print(f"  ✓ Added: {title}")

            # Add delay between requests (except for last one)
            if idx < self.starting_number + len(card_ids) - 1:
                time.sleep(delay)

        # Create DataFrame
        df = pd.DataFrame(rows)
        print(f"\n{'='*60}")
        print(f"Generated {len(df)} rows")
        print(f"{'='*60}")

        return df

    def save_csv(self, df: pd.DataFrame, filename: str = 'whatnot_upload.csv') -> str:
        """
        Save DataFrame to CSV in output directory with date appended

        Args:
            df: DataFrame to save
            filename: Base output filename (date will be appended)

        Returns:
            Path to saved file
        """
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)

        # Append current date to filename
        date_str = datetime.now().strftime('%Y-%m-%d')
        name_without_ext = Path(filename).stem
        ext = Path(filename).suffix
        filename_with_date = f"{name_without_ext}_{date_str}{ext}"

        filepath = output_dir / filename_with_date
        df.to_csv(filepath, index=False, encoding='utf-8')

        print(f"\n✓ CSV saved to: {filepath}")
        return str(filepath)


if __name__ == "__main__":
    # Configuration
    generator = WhatnotCSVGenerator(
        starting_number=1,  # Change this to start from a different number
        category="Trading Card Games",
        sub_category="One Piece Cards",
        shipping_profile="0-1 oz",
        offerable=True,  # Set to False if you don't want items to be offerable
        quantity=1,
        listing_type="Auction",
        price=1,
        hazmat="Not Hazmat",
        condition="Near Mint"
    )

    # Generate CSV from card list
    print(f"Generating CSV for {len(card_list)} cards...")
    print(f"Starting number: {generator.format_incremental_number(generator.starting_number)}")
    print(f"Card range: {card_list[0]} to {card_list[-1]}")

    df = generator.generate_csv(card_list, delay=0.5)

    if not df.empty:
        # Save to CSV
        filepath = generator.save_csv(df, 'whatnot_upload.csv')

        # Show preview
        print("\nFirst 3 rows preview:")
        print(df[['Title', 'SKU', 'Price']].head(3).to_string(index=False))
    else:
        print("\n⚠ No data generated!")
