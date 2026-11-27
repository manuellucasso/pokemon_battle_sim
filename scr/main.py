from pokemon import Pokemon
from trainer import Trainer
from battle import Battle
from move import Move
from move_manager import MoveManager
from data_loader import load_game_data, get_data_folder
from test_suite import test_suite
from server import start_server, network_print



def team_selection_phase(trainer, pokemon_data, num_pokemon=3):
    """
    Handles the interactive team selection for a trainer.
    Works for both local (keyboard) and remote (network) players.
    
    Returns:
        tuple: (list of pokemon names, chosen battle level)
    """
    chosen_names = []
    # Get a list of names from your global data
    available_names = list(pokemon_data.keys())
    
    # Notify both players who is currently selecting
    network_print(f"\n--- {trainer.name}'s Selection Phase ---", broadcast=True)

    # Building a formatted string for the list
    list_display = "\nAvailable Pokemon:\n"
    for index, name in enumerate(available_names):
        list_display += f"[{index}] {name.ljust(15)}"
        if (index + 1) % 4 == 0:  # Create 4 columns for better visibility
            list_display += "\n"
    
    # Display the list only to the person choosing to avoid spamming the other screen
    network_print(list_display, delay=0, is_me=trainer.is_local, broadcast=False)

    # 2. Selection Loop
    for i in range(num_pokemon):
        prompt = f"Select Pokemon {i+1} by index (0-{len(available_names)-1}): "
        
        if trainer.is_local:
            # --- Local Player Selection ---
            network_print(prompt, is_me=True, broadcast=False)
            idx = int(input("Index: "))
            selection = available_names[idx]
        else:
            # --- Remote Player Selection ---
            network_print(f"Waiting for {trainer.name} to choose...", is_me=True, broadcast=False)
            network_print(prompt, is_me=False, broadcast=False)
            
            # Use your existing ACTION tag system
            trainer.network_connection.send("ACTION|CHOOSE_POKEMON_BY_INDEX\n".encode('utf-8'))
            idx = int(trainer.network_connection.recv(1024).decode('utf-8').strip())
            selection = available_names[idx]
        
        chosen_names.append(selection)
        network_print(f"{trainer.name} chose {selection}!",is_me=trainer.is_local, broadcast=False)

    # 3. Level Selection (Guest only)
    chosen_level = 10
    if not trainer.is_local:
        network_print(f"{trainer.name}, set the battle level:", is_me=False, broadcast=False)
        trainer.network_connection.send("ACTION|CHOOSE_LEVEL\n".encode('utf-8'))
        chosen_level = int(trainer.network_connection.recv(1024).decode('utf-8').strip())
    
    return chosen_names, chosen_level



def start_game():
    """
    Main entry point for the Pokemon Battle Simulator.
    Handles data initialization and test cases.
    """
    network_print("--- Initializing Pokemon Battle Simulator ---") 

    # 1. Load the Global Moves Library (Pre-loading logic)
    # This ensures we only read the large CSV file once at startup
    base_path, parent_dir, data_dir = get_data_folder()
    
    # Make sure GLOBAL_POKEMON_DATA is properly populated here so your 
    # Trainer's create_team method can access the loaded data!
    GLOBAL_POKEMON_DATA, GLOBAL_MOVES_LIBRARY = load_game_data(data_dir)
     
    network_print("\n--- Game Data Loaded ---")

    # 2. Create the socket connection (Server)
    connection = start_server()
   
    # 4. Create the trainers using the new architecture
    
    # Manuel is local (uses keyboard)
    t1 = Trainer(name="Manuel", is_local=True)
    names_t1, _ = team_selection_phase(t1,GLOBAL_POKEMON_DATA)
    
    # Vinicius is remote (uses the network client)
    t2 = Trainer(name="Vinicius", is_local=False)

    # PLUG THE CONNECTION INTO HIS TRAINER CLASS!
    t2.network_connection = connection

    names_t2, battle_level = team_selection_phase(t2,GLOBAL_POKEMON_DATA)

    # Create the actual Pokemon objects using the selected names and level
    t1.create_team(names_t1, level=battle_level)
    t2.create_team(names_t2, level=battle_level)
       
    # 5. Start the battle
    print("\nStarting the battle engine...")
    battle = Battle(t1, t2, connection)
    
    # Assuming your main loop method in Battle is called 'start' or 'run_battle'
    # battle.run_battle()  <-- Use whichever method name actually starts the turns
    battle.start()
     #test_suite(GLOBAL_POKEMON_DATA, GLOBAL_MOVES_LIBRARY)  

    

if __name__ == "__main__":
    start_game()
    