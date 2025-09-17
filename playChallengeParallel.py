import requests
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from scen1 import decide
from scen2 import decide2
from scen3 import decide3
import random
import dotenv

base_url = "https://berghain.challenges.listenlabs.ai/"
playerID = PLAYER_ID

def createNewGame(scenario, playerID, retries=3):
    payload = f"/new-game?scenario={scenario}&playerId={playerID}"
    
    for attempt in range(retries):
        try:
            # Add small random delay to avoid overwhelming the server
            time.sleep(random.uniform(0.1, 0.3))
            response = requests.get(base_url + payload, timeout=30)
            response.raise_for_status()
            game_data = response.json()
            return game_data["gameId"]
        except (requests.exceptions.RequestException, requests.exceptions.SSLError) as e:
            if attempt < retries - 1:
                wait_time = (attempt + 1) * 2  # Exponential backoff
                print(f"Retry {attempt + 1}/{retries} after {wait_time}s delay: {e}")
                time.sleep(wait_time)
            else:
                raise e

def playScenario1(game_id=None):
    if game_id is None:
        gameID = createNewGame(1, playerID)
    else:
        gameID = game_id
    print(f"[S1] Started game with id = {gameID}")
    n, y, w, i = 0, 0, 0, 0
    person_data = None
    
    while n < 1000:
        # Get the next person (only for first iteration)
        if i == 0:
            payload = f"/decide-and-next?gameId={gameID}&personIndex={i}"
            response = requests.get(base_url + payload)
            response.raise_for_status()
            person_data = response.json()
        
        # Extract attributes
        w1 = int(person_data["nextPerson"]["attributes"]["well_dressed"])
        y1 = int(person_data["nextPerson"]["attributes"]["young"])
        
        # Make decision
        decision = decide(n, y, w, y1, w1)
        
        # Make the decision API call
        decision_payload = f"/decide-and-next?gameId={gameID}&personIndex={i}&accept={str(decision).lower()}"
        decision_response = requests.get(base_url + decision_payload)
        decision_response.raise_for_status()
        
        # Extract next person data from decision response for next iteration
        person_data = decision_response.json()
        
        # Update counters
        n += decision
        i += 1
        y += y1 * decision
        w += w1 * decision
        time.sleep(.02)
    
    print(f"[S1] Game {gameID} completed - Final counts: n={n}, y={y}, w={w}")
    return {"scenario": 1, "gameID": gameID, "accepted": n, "young": y, "well_dressed": w}

def playScenario2(game_id=None):
    if game_id is None:
        gameID = createNewGame(2, playerID)
    else:
        gameID = game_id
    print(f"[S2] Started game with id = {gameID}")
    n = t = w = c = b = i = 0
    person_data = None
    
    while n < 1000:
        # Get the next person (only for first iteration)
        if i == 0:
            payload = f"/decide-and-next?gameId={gameID}&personIndex={i}"
            response = requests.get(base_url + payload)
            response.raise_for_status()
            person_data = response.json()
        
        # Extract attributes
        t1 = int(person_data["nextPerson"]["attributes"]["techno_lover"])
        w1 = int(person_data["nextPerson"]["attributes"]["well_connected"])
        c1 = int(person_data["nextPerson"]["attributes"]["creative"])
        b1 = int(person_data["nextPerson"]["attributes"]["berlin_local"])
        
        # Make decision
        decision = decide2(n, t, w, c, b, t1, w1, c1, b1)
        
        # Make the decision API call
        decision_payload = f"/decide-and-next?gameId={gameID}&personIndex={i}&accept={str(decision).lower()}"
        decision_response = requests.get(base_url + decision_payload)
        decision_response.raise_for_status()
        
        # Extract next person data from decision response for next iteration
        person_data = decision_response.json()
        
        # Update counters
        n += decision
        i += 1
        t += t1 * decision 
        w += w1 * decision
        c += c1 * decision
        b += b1 * decision
        time.sleep(.02)
    
    print(f"[S2] Game {gameID} completed - Final counts: n={n}, t={t}, w={w}, c={c}, b={b}")
    return {"scenario": 2, "gameID": gameID, "accepted": n, "techno_lover": t, "well_connected": w, "creative": c, "berlin_local": b}

def playScenario3(game_id=None):
    if game_id is None:
        gameID = createNewGame(3, playerID)
    else:
        gameID = game_id
    print(f"[S3] Started game with id = {gameID}")
    n = u = i = f = q = v = g = idx = 0
    person_data = None
    
    while n < 1000:
        # Get the next person (only for first iteration)
        if idx == 0:
            payload = f"/decide-and-next?gameId={gameID}&personIndex={idx}"
            response = requests.get(base_url + payload)
            response.raise_for_status()
            person_data = response.json()
        
        # Extract attributes
        u1 = int(person_data["nextPerson"]["attributes"]["underground_veteran"])
        i1 = int(person_data["nextPerson"]["attributes"]["international"])
        f1 = int(person_data["nextPerson"]["attributes"]["fashion_forward"])
        q1 = int(person_data["nextPerson"]["attributes"]["queer_friendly"])
        v1 = int(person_data["nextPerson"]["attributes"]["vinyl_collector"])
        g1 = int(person_data["nextPerson"]["attributes"]["german_speaker"])
        
        # Make decision
        decision = decide3(n, u, i, f, q, v, g, u1, i1, f1, q1, v1, g1)
        
        # Make the decision API call
        decision_payload = f"/decide-and-next?gameId={gameID}&personIndex={idx}&accept={str(decision).lower()}"
        decision_response = requests.get(base_url + decision_payload)
        decision_response.raise_for_status()
        
        # Extract next person data from decision response for next iteration
        person_data = decision_response.json()
        
        # Update counters
        n += decision
        idx += 1
        u += u1 * decision 
        i += i1 * decision
        f += f1 * decision
        q += q1 * decision
        v += v1 * decision
        g += g1 * decision
        time.sleep(.02)
    
    print(f"[S3] Game {gameID} completed - Final counts: n={n}, u={u}, i={i}, f={f}, q={q}, v={v}, g={g}")
    return {"scenario": 3, "gameID": gameID, "accepted": n, "underground_veteran": u, "international": i, "fashion_forward": f, "queer_friendly": q, "vinyl_collector": v, "german_speaker": g}

def run_parallel_games(scenarios, num_games_per_scenario=1, max_workers=2, stagger_delay=1.0):
    """
    Run multiple games in parallel with better error handling and rate limiting.
    
    Args:
        scenarios: List of scenario numbers to run (e.g., [1, 2, 3])
        num_games_per_scenario: Number of games to run for each scenario
        max_workers: Maximum number of concurrent threads (reduced default)
        stagger_delay: Delay between starting each game to avoid overwhelming server
    """
    scenario_functions = {1: playScenario1, 2: playScenario2, 3: playScenario3}
    
    # Create list of tasks
    tasks = []
    for scenario in scenarios:
        for _ in range(num_games_per_scenario):
            tasks.append((scenario_functions[scenario], scenario))
    
    print(f"Starting {len(tasks)} games across {len(scenarios)} scenarios with max {max_workers} workers")
    print(f"Using stagger delay of {stagger_delay}s between game starts")
    start_time = time.time()
    
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit tasks with staggered delays
        future_to_task = {}
        for i, (func, scenario) in enumerate(tasks):
            if i > 0:
                time.sleep(stagger_delay)
            future = executor.submit(func)
            future_to_task[future] = (func.__name__, scenario)
            print(f"Submitted {func.__name__} for scenario {scenario} (task {i+1}/{len(tasks)})")
        
        # Collect results as they complete
        for future in as_completed(future_to_task):
            func_name, scenario = future_to_task[future]
            try:
                result = future.result()
                results.append(result)
                print(f"✓ Completed {func_name} for scenario {scenario}")
            except Exception as exc:
                print(f"✗ {func_name} for scenario {scenario} generated an exception: {exc}")
    
    end_time = time.time()
    print(f"\nAll games completed in {end_time - start_time:.2f} seconds")
    
    # Print summary
    print("\n=== RESULTS SUMMARY ===")
    for scenario in scenarios:
        scenario_results = [r for r in results if r["scenario"] == scenario]
        if scenario_results:
            print(f"\nScenario {scenario} ({len(scenario_results)} games):")
            for result in scenario_results:
                print(f"  Game {result['gameID'][:8]}... - Accepted: {result['accepted']}")
        else:
            print(f"\nScenario {scenario}: No successful games")
    
    return results

if __name__ == "__main__":
    # Example usage:
    
    # Conservative settings to avoid SSL errors
    run_parallel_games([3], num_games_per_scenario=4, max_workers=4, stagger_delay=1.0)
    
    # Or run all scenarios once each with conservative settings
    # run_parallel_games([1, 2, 3], num_games_per_scenario=1, max_workers=1, stagger_delay=3.0)
    
    # Or run multiple games of the same scenario for testing
    # run_parallel_games([3], num_games_per_scenario=3, max_workers=1, stagger_delay=2.0)