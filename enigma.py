from constants import alphabet, reflectors, rotors
import itertools
from typing import Dict
import copy


class PlugLead:
    """
    Collects a pair of letters, which maps to each other.
    """

    def __init__(self, mapping: str):
        mapping = mapping.upper()

        if len(mapping) != 2 or not mapping.isalpha():
            raise ValueError(
                "Invalid mapping, please ensure there are 2 letters in the string"
            )
        if mapping[0] == mapping[1]:
            raise ValueError(
                "Invalid mapping, a plug lead cannot connect a letter to itself!"
            )

        self.lead = mapping

    def encode(self, character: str) -> str:
        """Encodes a letter to its pair, otherwise return as is"""
        if len(character) != 1 or not character.isalpha():
            raise ValueError("Please ensure you are using a single letter!")
        character = character.upper()
        if character not in self.lead:
            return character

        return self.lead[1] if character == self.lead[0] else self.lead[0]


class Plugboard:
    """
    Plugboard will contain 10 PlugLeads, as well as
    check if the letters have been used previously in the PlugLead pairs.
    """

    def __init__(self):
        self.board = []
        self.letters_in_use = set()

    def add(self, lead: PlugLead):
        first_letter, second_letter = lead.lead[0], lead.lead[1]

        if first_letter in self.letters_in_use or second_letter in self.letters_in_use:
            raise ValueError(
                f"Letters already in use: {first_letter} or {second_letter}"
            )

        if len(self.board) == 10:
            raise ValueError("A plugboard can only take up to 10 leads!")

        self.board.append(lead)
        self.letters_in_use.add(first_letter)
        self.letters_in_use.add(second_letter)

    def add_multiple(self, pair_list: list[str]):
        for pair in pair_list:
            lead = PlugLead(pair)
            self.add(lead)

    def encode(self, character: str) -> str:
        for lead in self.board:
            character = lead.encode(character)
        return character


class Rotor:
    """Rotor mechanism class for the enigma machine.

    Attributes:
    mapping: The mapping of the rotor.
    notch_letter: The letter used as a notch for turnovers.
    ring_setting: The fixed offset of a rotor. Defaults to 1.
    position: The letter the rotor is currently positioned at. Defaults to A.
    """

    def __init__(
        self,
        mapping: str,
        notch_letter: str,
        ring_setting: int = 1,
        position: str = "A",
    ):
        if not position.isalpha() or len(position) != 1:
            raise ValueError("Position needs to be a letter")
        self.mapping = mapping
        self.notch = alphabet.index(notch_letter) if notch_letter else None
        self.ring_setting = (
            ring_setting - 1
        ) % 26  # This ensures ring_setting stays within 1-26
        self.position = alphabet.index(position.upper())

    @classmethod
    def get_rotor_data(cls, name: str, ring_setting: int = 1, position: str = "A"):
        """Collect rotor settings based on name of the rotor"""
        if name not in rotors:
            raise KeyError("Please use a valid rotor option.")
        mapping, notch = rotors[name]
        return cls(mapping, notch, ring_setting, position)

    def turnover(self):
        self.position = (self.position + 1) % 26

    def encode(self, character: str, direction: str) -> str:
        """Encodes a letter depending on forward (right to left) or reverse (left to right) pass"""
        if len(character) != 1 or not character.isalpha():
            raise ValueError("Please ensure you are using a single letter!")
        direction = direction.upper()
        signal = alphabet.index(character)

        offset = (signal + self.position - self.ring_setting) % 26
        if direction == "RL":
            pin = alphabet.index(self.mapping[offset])
        elif direction == "LR":
            pin = self.mapping.index(alphabet[offset])
        else:
            raise ValueError("Direction must be either 'RL' or 'LR'!")
        contact = (pin - self.position + self.ring_setting) % 26

        return alphabet[contact]


class Reflector:
    def __init__(self, name: str):
        if name not in reflectors:
            raise KeyError("Please use one of the valid reflector options.")

        self.mapping = reflectors[name]

        if len(self.mapping) != 26:
            raise ValueError("Invalid mapping size, must be 26 letters long!")

    def encode(self, character: str) -> str:
        """Return a letter based on the reflector's mapping"""
        if len(character) != 1 or not character.isalpha():
            raise ValueError("Please ensure you are using a single letter!")

        return self.mapping[alphabet.index(character)]


class EnigmaMachine:
    """Simulates an enigma machine, utilizing an optional plugboard, rotors and reflector.
       Handles plugboard swaps, rotor stepping and forward/reverse signal paths.
    Attributes:
    left: The left Rotor, which rotates if the middle Rotor is at its notch
    middle: The middle Rotor, which rotates if itself or the right Rotor is at its notch
    right: The right Rotor, which rotates with every keypress
    reflector: The reflector used by the machine
    plugboard: The plugboard used by the machine (made optional for tests not using it)
    fourth: An optional fourth Rotor that does not rotate.
    """

    def __init__(
        self,
        left: Rotor,
        middle: Rotor,
        right: Rotor,
        reflector: Reflector,
        plugboard: Plugboard = None,
        fourth: Rotor = None,
    ):

        self.left = left
        self.middle = middle
        self.right = right
        self.fourth = fourth
        self.reflector = reflector
        self.plugboard = plugboard

    def rotor_turnover(self):
        # Checking the notches first to ensure double-stepping can take place
        middle_turnover = (
            self.middle.position == self.middle.notch
            or self.right.position == self.right.notch
        )
        left_turnover = self.middle.position == self.middle.notch

        self.right.turnover()

        if middle_turnover:
            self.middle.turnover()

        if left_turnover:
            self.left.turnover()

    def encode_letter(self, character: str) -> str:
        """Encode a letter through the full path:
        Plugboard (if present) -> rotors incl. 4th if present (right to left) ->
        reflector -> rotors (left to right) -> plugboard
        Rotor turnover always takes place before encoding.
        """

        if len(character) != 1 or not character.isalpha():
            raise ValueError("Please ensure you are using a single letter!")
        character = character.upper()
        self.rotor_turnover()

        # Forward pass phase (encoding from right to left)
        character = self.plugboard.encode(character) if self.plugboard else character

        for rotor in (self.right, self.middle, self.left):
            character = rotor.encode(character, "RL")

        character = self.fourth.encode(character, "RL") if self.fourth else character

        character = self.reflector.encode(character)

        # Reverse pass phase (encoding from left to right)
        character = self.fourth.encode(character, "LR") if self.fourth else character

        for rotor in (self.left, self.middle, self.right):
            character = rotor.encode(character, "LR")

        character = self.plugboard.encode(character) if self.plugboard else character

        return character

    def encode_message(self, text: str) -> str:
        """Encoding message, allowing numbers/symbols for use in message"""
        result = []
        new_text = text
        for char in new_text:
            if char.isalpha():
                result.append(self.encode_letter(char))
            else:
                result.append(char)
        return "".join(result)
