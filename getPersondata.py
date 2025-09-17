import requests
import time
import json
import dotenv

base_url = "https://berghain.challenges.listenlabs.ai/"
playerID = PLAYER_ID

def createNewGame(scenario, playerID):
    payload = f"/new-game?scenario={scenario}&playerId={playerID}"
    response = requests.get(base_url + payload)
    response.raise_for_status()  # Raise an exception for bad status codes
    game_data = response.json()
    return game_data["gameId"]


def getPeopleFromScenario(Scenario):
    gameID = createNewGame(Scenario, playerID)
    print(f"Game started with ID: {gameID}")
    rejects = 0
    person_data = None
    
    listOfPeopleData = []

    while rejects < 10_000:
        # Get the next person (only for first iteration)
        if rejects == 0:
            payload = f"/decide-and-next?gameId={gameID}&personIndex={rejects}"
            response = requests.get(base_url + payload)
            response.raise_for_status()
            person_data = response.json()
        
        
        
        # Make the decision API call
        decision_payload = f"/decide-and-next?gameId={gameID}&personIndex={rejects}&accept=false"
        decision_response = requests.get(base_url + decision_payload)
        decision_response.raise_for_status()
        
        listOfPeopleData.append(person_data)

        # Extract next person data from decision response for next iteration
        person_data = decision_response.json()
        
        # Update counters
        rejects += 1
        if rejects % 10 ==0:
            print(rejects)
        time.sleep(.02)
    print("Game completed")
    return listOfPeopleData

if __name__ == "__main__":
    # scen3data = getPeopleFromScenario(3)
    
    # # Save to JSON file
    # with open('scen3data.json', 'w') as f:
    #     json.dump(scen3data, f, indent=2)
    #     scen3data = getPeopleFromScenario(3)
    
    scen2data = getPeopleFromScenario(2)
    with open('scen2data.json', 'w') as f:
        json.dump(scen2data, f, indent=2)
    print(f"Saved {len(scen2data)} people to scen2data.json")