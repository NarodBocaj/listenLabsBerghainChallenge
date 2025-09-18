This is my solution to the 2025 Listen Labs Berghain Challenge, which placed **102nd out of 1,330 participants**. The challenge is closed but can still be found here:  
<https://berghain.challenges.listenlabs.ai/>

![Berghain Challenge Leaderboard](leaderboardScreenshot.png)

## General Background
There is a file for each of the three scenarios (`scen1.py`, `scen2.py`, `scen3.py`). Each contains a `decide` function with the following signature:

```python
decide(totPeopleInClub, TotalAttr1, TotalAttr2, ... , TotalAttrN, Attr1, ..., AttrN):
# Attr1 is 0 if the person doesn't have the attribute, 1 if they do
```
This `decide` function calculates a score based on lagrangian multipliers dependent on the current attribute requirements that haven't been filled (with some other weightings for scenario 2 and 3) to calculate a score of particular person and returns true to accept them if the score is over a certain threshold. 
## Testing 
The challenge took the min score you ever got in any particular scenario so maximizing the chance of having a very low score, even if it hurt your average, was rewarded. This made monte carlo testing very important and each of the scenario python files have testing built in. There was some challenge in using the correlation data given in generating sample people to test for scenario 2 and 3 since they had 4 and 6 different traits respectively. Because of this I just made a sample dataset of people from the website and the monte carlo simulations for those scenarios picks random people from the website data instead of creating them from the distribution. All of the person creating functions are in `personGenerator.py` and `scen2data.json` and `scen3data.json` have the sampled people from the website.