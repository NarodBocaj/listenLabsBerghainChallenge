import random
import json


p_young = .3225
p_wellDressed = .3225
correlation = .18304299322062992

both = .1440
youngonly = .1785
welldressedonly = .1785
neither = .4990

def bothApprox(corr, p1, p2):
    return p1 * p2 + corr * (p1 * (1-p1) * p2 * (1-p2))**.5

# print(bothApprox(correlation, p_young, p_wellDressed))

def newPersonScen1():
    rng = random.random()

    if rng < both:
        y , w = 1, 1
    elif rng < both + youngonly:
        y , w = 1, 0
    elif rng < both + youngonly + welldressedonly:
        y , w = 0, 1
    else:
        y , w = 0, 0
    return [y, w]

with open('scen2data.json', 'r') as f:
    scen2data = json.load(f)

def newPersonScen2():
    # Get the length and select a random index
    data_length = len(scen2data)
    random_index = random.randint(0, data_length - 1)
    
    # Get the random person's attributes
    person_data = scen2data[random_index]
    attributes = person_data['nextPerson']['attributes']
    
    # Return attributes in the expected order: [t, w, c, b]
    return [
        int(attributes['techno_lover']),
        int(attributes['well_connected']),
        int(attributes['creative']),
        int(attributes['berlin_local'])
    ]

with open('scen3data.json', 'r') as f:
    scen3data = json.load(f)



def newPersonScen3():
    # Load the scenario 3 data from JSON file

    
    # Get the length and select a random index
    data_length = len(scen3data)
    random_index = random.randint(0, data_length - 1)
    
    # Get the random person's attributes
    person_data = scen3data[random_index]
    attributes = person_data['nextPerson']['attributes']
    
    # Return attributes in the expected order: [u, i, f, q, v, g]
    return [
        int(attributes['underground_veteran']),
        int(attributes['international']),
        int(attributes['fashion_forward']),
        int(attributes['queer_friendly']),
        int(attributes['vinyl_collector']),
        int(attributes['german_speaker'])
    ]

if __name__ == "__main__":
    print(newPersonScen1())
    print(newPersonScen2())
    print(newPersonScen3())