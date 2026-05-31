from enigma import Plugboard, Rotor, Reflector, EnigmaMachine
from constants import reflectors, rotors

machine_configs = {
    "wehrmacht": {
        "rotors": ["I", "II", "III"],
        "ring_settings": [1, 1, 1],
        "positions": ["A", "A", "A"],
        "reflector": "B",
        "plugboard": [],
    },
    "kriegsmarine": {
        "rotors": ["I", "IV", "II", "Beta"],
        "ring_settings": [1, 1, 1, 1],
        "positions": ["A", "A", "A", "A"],
        "reflector": "Thin B",
        "plugboard": [],
    },
    "swiss-k": {
        "rotors": ["Swiss-I", "Swiss-II", "Swiss-III"],
        "ring_settings": [1, 1, 1],
        "positions": ["A", "A", "A"],
        "reflector": "Swiss",
        "plugboard": [],
    },
    "custom": None,
}


def main_menu():
    print("1. Encode a letter.")
    print("2. Encode my string.")
    print("3. Encode a text file")
    print("9. Quit")


def create_custom_machine():
    """Custom machine creation of the user's choice"""
    print("Please state your rotor settings!")
    rotor_options = list(rotors.keys())
    reflector_options = list(reflectors.keys())

    print(f"Select your leftmost rotor from these options: {rotor_options}")
    left = input("> ")
    if left not in rotor_options:
        print("Invalid rotor.")
        return None
    left_ring, left_pos = rotor_spec()
    print(f"Left rotor: {left}, Ring setting: {left_ring}, Position: {left_pos}")

    print(f"Please select your middle rotor from these options: {rotor_options}")
    middle = input("> ")
    if middle not in rotor_options:
        print("Invalid rotor.")
        return None
    middle_ring, middle_pos = rotor_spec()
    print(
        f"Middle rotor: {middle}, Ring setting: {middle_ring}, Position: {middle_pos}"
    )

    print(f"Please select your rightmost rotor from these options: {rotor_options}")
    right = input("> ")
    if right not in rotor_options:
        print(f"Please select a valid rotor from these options.")
        return None
    right_ring, right_pos = rotor_spec()
    print(f"Right rotor: {right}, Ring setting: {right_ring}, Position: {right_pos}")

    # Creating lists based off of the 3 created rotors
    rotor_names = [left, middle, right]
    ring_settings = [left_ring, middle_ring, right_ring]
    positions = [left_pos, middle_pos, right_pos]

    print("Would you like a fourth rotor? (Y/N)")
    use_fourth = input("> ").upper()
    fourth = None
    if use_fourth == "Y":
        print(f"Select your fourth rotor from these options: {rotor_options}")
        fourth = input("> ")
        if fourth not in rotor_options:
            print("Invalid rotor.")
            return None
        fourth_ring, fourth_pos = rotor_spec()
        rotor_names.append(fourth)
        ring_settings.append(fourth_ring)
        positions.append(fourth_pos)
        print(
            f"Fourth rotor: {fourth}, Ring setting: {fourth_ring}, Position: {fourth_pos}"
        )

    print(f"Select your reflector from these options: {reflector_options}")
    refl = input("> ")
    if refl not in reflector_options:
        print("Invalid reflector.")
        return None
    print(f"Reflector: {refl}")

    # Plugboard creation
    print("Enter plugboard pairs (e.g. AB CD EF), or press Enter for none:")
    pb_input = input("> ").upper()
    leads = []
    if pb_input:
        try:
            leads = [pair for pair in pb_input.split()]
            print(f"Plugboard: {leads}")
        except Exception:
            print("Invalid plugboard format.")
            return None

    return {
        "rotors": rotor_names,
        "ring_settings": ring_settings,
        "positions": positions,
        "reflector": refl,
        "plugboard": leads,
    }


def rotor_spec() -> tuple[int, str]:
    """Collect ring setting and position for rotor"""
    print("What is the ring setting of this rotor? (1-26)")
    ring_setting = input("> ")
    if not ring_setting.isdigit() or int(ring_setting) not in range(1, 27):
        print("Invalid ring setting. Defaulting to 1.")
        ring_setting = 1
    print("What is the position of this rotor? (A-Z)")
    position = input("> ")
    if len(position) != 1 or not position.isalpha():
        print("Invalid position. Defaulting to A.")
        position = "A"
    return int(ring_setting), position.upper()


def build_machine(config) -> EnigmaMachine:
    """Create Enigma Machine using settings gathered from machine_configs"""
    rotor_data = []
    for name, ring_setting, position in zip(
        config["rotors"], config["ring_settings"], config["positions"]
    ):
        rotor_data.append(Rotor.get_rotor_data(name, ring_setting, position))

    reflector = Reflector(config["reflector"])

    plugboard = None
    if config["plugboard"]:
        plugboard = Plugboard()
        plugboard.add_multiple(config["plugboard"])

    if len(rotor_data) == 3:
        return EnigmaMachine(
            rotor_data[0], rotor_data[1], rotor_data[2], reflector, plugboard
        )
    else:
        return EnigmaMachine(
            rotor_data[0],
            rotor_data[1],
            rotor_data[2],
            reflector,
            plugboard,
            rotor_data[3],
        )


def enigma_settings() -> EnigmaMachine:
    """Picking the enigma machine to use for encoding"""
    print("First things first, what Enigma Machine would you like to use?")
    print("1. M3 Wehrmacht Standard (Rotors I, II, III w/ Reflector B)")
    print("2. M4 Kriegsmarine U-boat (Rotors Beta, I, IV, II w/ Reflector Thin B)")
    print(
        "3. Swiss Enigma K (Rotors Swiss-I, Swiss-II, Swiss-III w/ Reflector Swiss-UKW)"
    )
    print("4. Create my own Enigma Machine!")
    print("5. Go back")

    option = input("> ")

    if option not in ["1", "2", "3", "4", "5"]:
        print("Please pick a valid option: 1, 2, 3, 4 or 5")
    elif option == "1":
        return build_machine(machine_configs["wehrmacht"])
    elif option == "2":
        return build_machine(machine_configs["kriegsmarine"])
    elif option == "3":
        return build_machine(machine_configs["swiss-k"])
    elif option == "4":
        if machine_configs["custom"]:
            print(
                "You already have a custom machine configuration. Would you like to overwrite it? Y/N"
            )
            choice = input("> ").upper()
            if choice == "Y":
                new_machine = create_custom_machine()
                if new_machine:
                    machine_configs["custom"] = new_machine
        else:
            machine_configs["custom"] = create_custom_machine()

        return build_machine(machine_configs["custom"])

    elif option == "5":
        return None


def enigma_gui():
    """GUI Concept which lets users encode/decode letters or strings using
    built-in defaults or their own custom machine.
    """
    print("Welcome to my Enigma Machine Simulator!")

    while True:
        main_menu()
        print("What would you like to do?")
        option = input("> ")

        if option.upper() in ["9", "QUIT", "EXIT", "LEAVE"]:
            print("Goodbye, see you next time!")
            break

        if option == "1":
            machine = enigma_settings()
            if not machine:
                continue
            print("Enter a single letter.")
            user_text = input("> ")
            if len(user_text) != 1 or not user_text.isalpha():
                print("Please enter a single letter!")
            print(
                f"\nEncoded: {machine.encode_letter(user_text)}, was: {user_text.upper()}\n"
            )
        elif option == "2":
            machine = enigma_settings()
            print("Enter your string:")
            user_text = input("> ")
            print(f"\nEncoded: {machine.encode_message(user_text)}\n")
        elif option == "3":
            machine = enigma_settings()
            if not machine:
                continue
            print("Enter the path to the text file you want to encode.")
            path = input("> ")
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
            except FileNotFoundError:
                print("File not found. Please check the path and try again.")
                continue
            except UnicodeDecodeError:
                print("This file is not a valid UTF‑8 text file.")
                continue
            if not content:
                print("The file is empty.")
                continue
            print(f"\nEncoded output: {machine.encode_message(content)}\n")
        else:
            print("Please pick a valid option.")


if __name__ == "__main__":
    enigma_gui()
