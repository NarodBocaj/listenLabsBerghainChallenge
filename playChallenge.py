import requests
import time
from scen1 import decide
from scen2 import decide2
from scen3 import decide3
import dotenv

base_url = "https://berghain.challenges.listenlabs.ai/"
playerID = PLAYER_ID

def createNewGame(scenario, playerID):
    payload = f"/new-game?scenario={scenario}&playerId={playerID}"
    response = requests.get(base_url + payload)
    response.raise_for_status()  # Raise an exception for bad status codes
    game_data = response.json()
    return game_data["gameId"]


def playScenario1():
    gameID = createNewGame(1, playerID)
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
    print("Game completed")

def playScenario2():
    gameID = createNewGame(2, playerID)
    print(f"Started game with id = {gameID}")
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
    print("Game completed")

def playScenario3():
    gameID = createNewGame(3, playerID)
    print(f"Started game with id = {gameID}")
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
    print("Game completed")



if __name__ == "__main__":
    # playScenario1()
    playScenario2()
    # playScenario3()

        