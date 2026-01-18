oplist = [30, 114, 39, 15, 84,69, 79, 18, 39, 52, 34, 53, 57, 82, 109, 114, 8, 46, 58, 34, 60, 109, 82, 109, 110, 80, 106, 7, 16, 77, 92, 114, 91, 8, 98, 91, 115, 46, 15, 63, 115, 47, 92, 63, 2, 1, 1, 36, 53, 84,
        ]

setlist = "08"


class CardFormatter:
    def __init__(self, oplist, setlist):
        self.oplist = oplist
        self.setlist = setlist

    def format_cards(self):
        """
        Format card numbers as OP{setlist}-{number}
        Numbers are zero-padded to 3 digits.
        """
        formatted_cards = []
        for num in self.oplist:
            # Pad number with leading zeros to make it 3 digits
            padded_num = str(num).zfill(3)
            # Create the card identifier in uppercase format (e.g., OP08-084)
            card_id = f"OP{self.setlist}-{padded_num}"
            formatted_cards.append(card_id)
        return formatted_cards


# Create formatter instance and generate card list
formatter = CardFormatter(oplist, setlist)
card_list = formatter.format_cards()

print(f"Number of cards: {len(oplist)}")
print(f"Formatted cards: {card_list[:5]}...")  # Show first 5 as example