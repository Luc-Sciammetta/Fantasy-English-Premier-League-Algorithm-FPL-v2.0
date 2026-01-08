import requests, json
from pprint import pprint
import os
import math
# import pandas as pd

#if a star player gets injured or there is a better one to buy, ONLY replace it with another star player
#time weight? https://medium.com/@neelthakurdas8114/using-algorithms-to-build-the-ultimate-fantasy-premier-league-team-6af7856bd52e

#TODO: figure this stuff out
# SESSION = requests.session()

# URL = 'https://users.premierleague.com/accounts/login/'
# PAYLOAD = {
#  'password': '<#LucAITeam15>',
#  'login': '<melanie.sciammetta@gmail.com>',p
#  'redirect_uri': 'https://fantasy.premierleague.com/a/login',
#  'app': 'plfpl-web'
# }
# SESSION.post(URL, data=PAYLOAD)

# M = SESSION.get('https://fantasy.premierleague.com/drf/my-team/<2434851>')
# for i in M:
#     pprint(i['b'])


# base url for all FPL API endpoints
BASE_URL = 'https://fantasy.premierleague.com/api/'
# get data from bootstrap-static endpoint
P = requests.get(BASE_URL+'bootstrap-static/').json()

#player stuff
LISTOFPLAYERS = P['elements']
LISTOFPLAYERS = sorted(LISTOFPLAYERS, key=lambda x: x['id'])
#pprint(LISTOFPLAYERS)

#teams stuff
# pd.set_option('display.max_columns', None)
# TEAMSSTUFF = P['teams']
# #pprint(TEAMS)

BASE_URL = 'https://fantasy.premierleague.com/api/fixtures/'
# get data from fixtures endpoint
F = requests.get(BASE_URL).json()
FIXTURES = []
for fixture in F:
    FIXTURES.append(fixture)

GAMEWEEK = 0
TEAMS = {1: 'Arsenal', 2: 'Aston Villa', 3: 'Bournemouth', 4: 'Brentford', 5:'Brighton', 6:'Burnley', 7:'Chelsea', 8:'Crystal Palace', 9:'Everton', 10:'Fulham', 11:'Liverpool', 12:'Luton Town', 13:'Man City', 14:'Man Utd', 15:'Newcastle', 16:"Nott'm Forest", 17:'Sheffield Utd', 18:'Spurs', 19:'West Ham', 20:'Wolves'}

playerScores = []
FACTORS = [8.566195815618697, 6.043292303695921, 1, 1.6775124218770538, 7.702570402727867, 1, 5.913652725164335, 4.902875807180285, 5.088175391794094, 8.518995662555387, 1, 7.2886519721997445, 7.974975289287393, 10.890001626624318, 10.373756424538517, 10.480891963607638, 11.10431225413494, 18.631899916168788, 2.6448418773863107, 2.46362209542748, 2.5033839923569827, 1, 14.669999268179698, 1, 1, 11.330849214666452, 1]
def main():
    global GAMEWEEK
    #have the algorithm make a prediction for when it wants to play the wildcard, free hit, bench boost, and triple captain and do it first
    #doing it first will allow the algorithm to do less work, as it'll know if it needs to make a new team or not
    GAMEWEEK = int(input('What gameweek is next? (1-38) ')) - 1 #gets the gameweek (-1 is for the offset)
    
    starPlayerAmount = 3
    if input('Create a team? (y/n) ') == 'y':
        myTeam = createTeam(1000, starPlayerAmount, 2, 5, 5, 3)
        print()
        print('Your team:')
        for player in myTeam:
            print(player['web_name'], player['id'], TEAMS[player['team']])
            
    else:
        bankInput = 10*float(input('How much money is in the bank? ')) #gets the amount of money in the bank
        transfersLeft = int(input('How many transfers do you have left? ')) #gets the amount of transfers left
        
        myTeamID = [353, 308, 516, 540, 362, 85, 263, 326, 590, 427, 403, 283, 89, 29, 77]    
        myTeam = getMyTeamFromID(myTeamID)

        print()
        print('Your team:')
        for player in myTeam:
            print(player['web_name'], player['id'], TEAMS[player['team']])
        print()
        worstPlayerList = getWorstPlayers(myTeam, starPlayerAmount, [1, 3, 5]) #gets the worst players in the team ordered from worst to best excluding the star players
        worstStarPlayerList = getWorstPlayers(myTeam, 0, [2, 3] , 3) #gets the worst star players in the team ordered from worst to best
        replacementPlayers = getTransferPlayer(worstPlayerList, myTeam, transfersLeft, bankInput, 0, [1, 3, 5]) #gets the best player to replace the worst player, 
        replacementStarPlayers = getTransferPlayer(worstStarPlayerList, myTeam, transfersLeft, bankInput, 0, [2, 3]) #gets the best player to replace the worst star player
        toReplace = choosePlayersToReplace(replacementPlayers, replacementStarPlayers, transfersLeft, bankInput)   
        if toReplace != []:
            for group in toReplace:
                print(f'You should replace {group[1]["web_name"]} ({group[1]["id"]}) with {group[0]["web_name"]} ({group[0]["id"]}) because they have a score diff of {group[2]}')
                myTeam.remove(group[1])
                myTeam.append(group[0])

        else:
            print('You should not make any transfers')

    configs = [
        [1, 4, 3, 3],
        [1, 3, 4, 3],
        [1, 4, 4, 2],
        [1, 3, 5, 2],
        [1, 5, 4, 1],
        [1, 4, 5, 1],
        [1, 5, 3, 2],
    ]
    bestTeam = []
    bestScore = 0
    bestTeamBench = []
    bestTeamBenchScore = 0
    bestConfig = []
    bestStuff = []
    for config in configs:
        teamStuff = getGWTeam(config, myTeam, starPlayerAmount) #team, bench, score, benchScore, bestPlayer, bestPlayerScore, secondBestPlayer, secondBestPlayerScore, config
        teamScore = teamStuff[2]
        team = teamStuff[0]
        if teamScore > bestScore:
            bestStuff = teamStuff
            bestScore = teamScore
            bestTeam = team
            bestTeamBench = teamStuff[1]
            bestTeamBenchScore = teamStuff[3]
            bestConfig = teamStuff[8]

    print()
    print('Best team: for gameweek', GAMEWEEK+1)
    print('config:', bestConfig)
    print()
    for player in bestTeam:
        if player['element_type'] == 1:
            print(f'GK: {player["web_name"]}, {getPlayerScore(player, [1, 3, 5], 1)}')
    for player in bestTeam:
        if player['element_type'] == 2:
            print(f'D: {player["web_name"]}, {getPlayerScore(player, [1, 3, 5], 1)}')
    for player in bestTeam:
        if player['element_type'] == 3:
            print(f'M: {player["web_name"]}, {getPlayerScore(player, [1, 3, 5], 1)}')
    for player in bestTeam:
        if player['element_type'] == 4:
            print(f'F: {player["web_name"]}, {getPlayerScore(player, [1, 3, 5], 1)}')
    for player in bestTeamBench:
        print(f'Bench: {player["web_name"]}, {getPlayerScore(player, [1, 3, 5], 1)}')

    print()
    print(f'The capitain is {bestStuff[4]["web_name"]} with a score of {bestStuff[5]}')
    print(f'The vice capitain is {bestStuff[6]["web_name"]} with a score of {bestStuff[7]}')
    print()
    print(f'The score of the team is {bestScore}')
    print(f'The score of the bench is {bestTeamBenchScore}')
   

def getGWTeam(config, myTeam, starPlayerAmount): #I've added a feature where the star players are always in the gwteam
    global GAMEWEEK
    team = []
    bench = []
    goalies = config[0]
    defenders = config[1]
    midfielders = config[2]
    forwards = config[3]
    score = 0
    benchScore = 0
    bestPlayer = ''
    bestPlayerScore = 0
    secondBestPlayer = ''
    secondBestPlayerScore = 0
    starPlayersUsed = 0
    for i in range(starPlayerAmount):
        playerScore = getPlayerScore(myTeam[i], [1, 3, 5], 1)
        if playerScore > bestPlayerScore:
            secondBestPlayerScore = bestPlayerScore
            secondBestPlayer = bestPlayer
            bestPlayerScore = playerScore
            bestPlayer = myTeam[i]
        elif playerScore > secondBestPlayerScore:
            secondBestPlayerScore = playerScore
            secondBestPlayer = myTeam[i]
        if myTeam[i]['element_type'] == 1 and goalies > 0:
            team.append(myTeam[i])
            goalies -= 1
            score += playerScore
            starPlayersUsed += 1
        elif myTeam[i]['element_type'] == 1 and goalies == 0 :
            bench.append(myTeam[i])
            benchScore += playerScore
        if myTeam[i]['element_type'] == 2 and defenders > 0:
            team.append(myTeam[i])
            defenders -= 1
            score += playerScore
            starPlayersUsed += 1
        elif myTeam[i]['element_type'] == 2 and defenders == 0 :
            bench.append(myTeam[i])
            benchScore += playerScore
        if myTeam[i]['element_type'] == 3 and midfielders > 0:
            team.append(myTeam[i])
            midfielders -= 1
            score += playerScore
            starPlayersUsed += 1
        elif myTeam[i]['element_type'] == 3 and midfielders == 0 :
            bench.append(myTeam[i])
            benchScore += playerScore
        if myTeam[i]['element_type'] == 4 and forwards > 0:
            team.append(myTeam[i])
            forwards -= 1
            score += playerScore
            starPlayersUsed += 1
        elif myTeam[i]['element_type'] == 4 and forwards == 0 :
            bench.append(myTeam[i])
            benchScore += playerScore

    if starPlayersUsed < starPlayerAmount:
        return [[], [], 0, 0, '', 0, '', 0, config]
    
    everyoneElse = []
    for i in range(starPlayerAmount, len(myTeam)):
        playerScore = getPlayerScore(myTeam[i], [1, 3, 4, 5], 1)
        everyoneElse.append([myTeam[i], playerScore])
    everyoneElse = sorted(everyoneElse, key=lambda x: x[1], reverse=True)
    
    for player in everyoneElse:
        if player[1] > bestPlayerScore:
            secondBestPlayerScore = bestPlayerScore
            secondBestPlayer = bestPlayer
            bestPlayerScore = player[1]
            bestPlayer = player[0]
        elif player[1] > secondBestPlayerScore:
            secondBestPlayerScore = player[1]
            secondBestPlayer = player[0]
        if player[0]['element_type'] == 1 and goalies > 0:
            team.append(player[0])
            goalies -= 1
            score += player[1]
        elif player[0]['element_type'] == 1 and goalies == 0 :
            bench.append(player[0])
            benchScore += player[1]
        if player[0]['element_type'] == 2 and defenders > 0:
            team.append(player[0])
            defenders -= 1
            score += player[1]
        elif player[0]['element_type'] == 2 and defenders == 0 :
            bench.append(player[0])
            benchScore += player[1]
        if player[0]['element_type'] == 3 and midfielders > 0:
            team.append(player[0])
            midfielders -= 1
            score += player[1]
        elif player[0]['element_type'] == 3 and midfielders == 0 :
            bench.append(player[0])
            benchScore += player[1]
        if player[0]['element_type'] == 4 and forwards > 0:
            team.append(player[0])
            forwards -= 1
            score += player[1]
        elif player[0]['element_type'] == 4 and forwards == 0 :
            bench.append(player[0])
            benchScore += player[1]
    
  
    return [team, bench, score, benchScore, bestPlayer, bestPlayerScore, secondBestPlayer, secondBestPlayerScore, config]
    

def choosePlayersToReplace(replacementPlayers, replacementStarPlayers, transfersLeft, bankInput):
    possibleTransferPlayers = []
    for player in replacementPlayers:
        possibleTransferPlayers.append(player)
    for player in replacementStarPlayers:
        possibleTransferPlayers.append(player)
    toReplace = []
    possibleTransferPlayers = sorted(possibleTransferPlayers, key=lambda x: x[2], reverse=True)
    if possibleTransferPlayers != []:
        for i in range(transfersLeft):
            bankInput = bankInput + possibleTransferPlayers[i][1]['now_cost']
            if possibleTransferPlayers[i][0]['now_cost'] <= bankInput:
                toReplace.append(possibleTransferPlayers[i])
                bankInput -= possibleTransferPlayers[i][0]['now_cost']

    return toReplace


def getTransferPlayer(worstPlayerList, myTeam, transfersLeft, bankInput, index, factors): #might work, but might not idk
    replacementPlayers = []
    for player in worstPlayerList: #there is the player and the player's score here
        if transfersLeft == 0:
            break
        if index <= 3 and factors == [1, 3, 5]: #we don't want to replace the star players
            index += 1
            continue
        teamWithoutWorstPlayer = []
        for item in myTeam:
            teamWithoutWorstPlayer.append(item)
        teamWithoutWorstPlayer.remove(player[0])
        playerCost = player[0]['now_cost']
        bankInput += playerCost
        playerScore = player[1]
        unavailableTeams = getUnavailableTeams(teamWithoutWorstPlayer)
        possiblePlayers = getEveryoneElse(teamWithoutWorstPlayer)
        for newPlayer in possiblePlayers:
            exit = False
            for group in replacementPlayers:
                if newPlayer == group[0]:
                    exit = True
                    break
            if exit == True:
                continue
            if newPlayer['status'] != 'a':
                continue
            if newPlayer['team'] in unavailableTeams:
                continue
            if newPlayer == player[0]:
                break #this means that we can't find anyone better
            if newPlayer['now_cost'] <= bankInput:
                if newPlayer['element_type'] == player[0]['element_type']:
                    if factors == [2, 3]: #if we are looking for a star player
                        if newPlayer['now_cost'] > 80:
                            # print(getPlayerScore(newPlayer, factors, 5) - playerScore)
                            if getPlayerScore(newPlayer, factors, 5) - playerScore > 5: #TODO, find a value for the diff in score needed
                                newPlayerScore = getPlayerScore(newPlayer, factors, 5)
                                replacementPlayers.append([newPlayer, player[0], newPlayerScore - playerScore])
                                transfersLeft -= 1
                                bankInput -= newPlayer['now_cost']
                                teamWithoutWorstPlayer.append(newPlayer)
                                break  
                    else:
                        # print(getPlayerScore(newPlayer, factors, 5) - playerScore)
                        if getPlayerScore(newPlayer, factors, 5) - playerScore > 5: #TODO, find a value for the diff in score needed
                            newPlayerScore = getPlayerScore(newPlayer, factors, 5)
                            replacementPlayers.append([newPlayer, player[0], newPlayerScore - playerScore])
                            transfersLeft -= 1
                            bankInput -= newPlayer['now_cost']
                            teamWithoutWorstPlayer.append(newPlayer)
                            break  
        index += 1        
        
    return replacementPlayers


def getPlayerScore(player, factors, lookAheadAmount): #TODO: basically the whole thing needs to be done
    global playerScores
    global GAMEWEEK
    global FACTORS
    #TODO: find values for the weights
    ppm = 0
    ppmFactor = FACTORS[0]
    totalPoints = 0
    totalPointsFactor = FACTORS[1] / GAMEWEEK
    form = 0
    formFactor = FACTORS[2]
    minutesPlayed = 0
    minutesPlayedFactor = FACTORS[3]
    fixtures = 0
    fixturesFactor = FACTORS[4]

    if 1 in factors:
        ppm = getPlayerPointsPerMil(player) * ppmFactor
    if 2 in factors:
        totalPoints = getPlayerTotalPoints(player) * totalPointsFactor
    if 3 in factors:
        form = getPlayerForm(player) * formFactor
    if 4 in factors:
        minutesPlayed = getPlayerMinutesPlayed(player) / GAMEWEEK * minutesPlayedFactor
    if 5 in factors:
        fixtures = getPredictedFixturesScores(player, lookAheadAmount) * fixturesFactor

    score = fixtures + ppm + totalPoints + form + minutesPlayed

    if player['status'] == 'i' or player['status'] == 'u':
        score = 0
    elif player['status'] == 'd':
        score = score / FACTORS[26]
    return score


def getWorstPlayers(team, starPlayers, factors, ending = 15,):
    
    players = []
    for i in range(starPlayers, ending):
        playerScore = getPlayerScore(team[i], factors, 5) #this should look for the upcoming fixtures as well as the current fixtures
        players.append([team[i], playerScore])
    
    players = sorted(players, key=lambda x: x[1])
    return players


def createTeam(budget, starPlayersAmount, goalieAmount, defenderAmount, midfielderAmount, forwardAmount):
    #TODO: costs are not quite the same here and in-game.
    myTeam = []
    playersNeeded = goalieAmount + defenderAmount + midfielderAmount + forwardAmount
    starPlayers = getTopStarPlayers()
    unavailableTeams = []
    for i in range(starPlayersAmount): #top n star Players gets added to the team
        unavailableTeams = getUnavailableTeams(myTeam)
        if starPlayers[i]['team'] in unavailableTeams:
            continue
        myTeam.append(starPlayers[i])
        budget -= starPlayers[i]['now_cost']
        playersNeeded -= 1
        playerPosition = starPlayers[i]['element_type']
        if playerPosition == 1:
            goalieAmount -= 1
        elif playerPosition == 2:
            defenderAmount -= 1
        elif playerPosition == 3:
            midfielderAmount -= 1
        elif playerPosition == 4:
            forwardAmount -= 1
    restOfPlayers = getEveryoneElse(myTeam) #since the myTeam has the players that are already in the team, we can use this to know which players we should exclude from the list of everyone else
    index = 0
    while playersNeeded > 0:
        player = restOfPlayers[index]
        unavailableTeams = getUnavailableTeams(myTeam)
        if player['team'] not in unavailableTeams:
            if player['now_cost'] <= budget:
                playerPosition = player['element_type']
                if playerPosition == 1 and goalieAmount > 0:
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    goalieAmount -= 1
                if playerPosition == 2 and defenderAmount > 0:
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    defenderAmount -= 1
                if playerPosition == 3 and midfielderAmount > 0:
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    midfielderAmount -= 1
                if playerPosition == 4 and forwardAmount > 0:
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    forwardAmount -= 1
            
        if index == len(restOfPlayers) - 1:
            myTeam = []
            break
        index += 1
    
    if myTeam != []:
        print(f'Budget left: {budget}')
    else:
        print("Could not make a team!!! :(")

    return myTeam


def getEveryoneElse(playersPicked):
    factors = [1, 3, 4, 5] #ppm, form, minutesPlayed, fixtures
    possiblePlayerScores = []
    for player in LISTOFPLAYERS:
        if player not in playersPicked:
            if player['status'] != 'a':
                continue
            if getPlayerMinutesPlayed(player) < GAMEWEEK * 62: #make sure that they play for a decent amount of time each gw
                continue
            playerScore = getPlayerScore(player, factors, 5)
            possiblePlayerScores.append([player, playerScore])
            # print(player['web_name'], playerScore, player['now_cost'])
    
    possiblePlayerScores = sorted(possiblePlayerScores, key=lambda x: x[1], reverse=True)
    possiblePlayers = []
    for item in possiblePlayerScores:
        possiblePlayers.append(item[0])

    return possiblePlayers
            

def getTopStarPlayers():
    global FACTORS
    factors = [2, 3] #totalPoints, form
    possiblePlayers = []
    for player in LISTOFPLAYERS:
        playerScore = getPlayerScore(player, factors, 5)
        # print(player['web_name'], playerScore, player['now_cost'])
        if player['status'] != 'a':
            continue
        if player['now_cost'] >= 80 and playerScore >= FACTORS[5]:
            possiblePlayers.append(player)

    possiblePlayers = sorted(possiblePlayers, key=lambda x: x['total_points'], reverse=True)
    return possiblePlayers


def getUnavailableTeams(team):
    unavailableTeams = []
    for i in range(1, 21): #every team in the league
        count = 0
        for player in team:
            if player['team'] == i:
                count += 1
        if count >= 3:
            unavailableTeams.append(i)   

    return unavailableTeams


def getPlayerPointsPerMil(player):
    pointsPerMil = player['total_points'] / (player['now_cost']/10)
    return pointsPerMil


def getPlayerTotalPoints(player):
    totalPoints = player['total_points']
    return totalPoints


def getPlayerMinutesPlayed(player):
    minutes = player['minutes']
    return minutes


def getPlayerForm(player):
    form = player['form']
    return float(form)


def getPredictedFixturesScores(player, lookAheadAmount):
    global GAMEWEEK
    #for the next few games in the future:
    #look at who they will be playing against and how they have fared in the past (goals, assists, clean sheets, saves, cards)
    #look at how the team has fared in the past against the team they are playing against (win, loss, draw)
    #look at how the team is doing now (in the past few gws) -- could create a function for team form
    #see whether they are home or away --> bonus for home games

    playerTeam = player['team']
    playerFixtures = []
    for fixture in FIXTURES:
        if fixture['team_h'] == playerTeam or fixture['team_a'] == playerTeam:
            playerFixtures.append(fixture)

    score = 0
    for gw in range(GAMEWEEK, GAMEWEEK + lookAheadAmount):
        if gw >= 38:
            break
        gwFixture = playerFixtures[gw]
        fixtureData = getFixtureData(playerTeam, gwFixture, playerFixtures) #difficultyDiffNow, homeNow, teamGoalsPast, opponentGoalsPast, cleanSheetPast
        playerData = getPlayerDataForGameweek(player, playerFixtures, gwFixture) #goals, assists, yellow cards, red cards, saves
        score += calculateFixtureScore(fixtureData, playerData, player)

    #TODO: function for team's form lately
    return score


def calculateFixtureScore(fixtureData, playerData, player):
    global FACTORS
    #playerData = [goals, assists, yellow cards, red cards, saves]
    #fixtureData = [difficultyDiffNow, homeNow, teamGoalsPast, opponentGoalsPast, cleanSheetPast]
    #TODO: this needs to be adjusted
    score = 0
    if player['element_type'] == 3: #defender
        if fixtureData[4] == True: #cleanSheetPast
            score += 4
        score -= fixtureData[3] * FACTORS[6] #opponentGoalsPast
        score += playerData[0] * FACTORS[7] #goals
        score += playerData[1] * FACTORS[8] #assists
        score -= playerData[2] * FACTORS[9] #yellow cards
        score -= playerData[3] * FACTORS[10] #red cards
    elif player['element_type'] == 4: #goalie
        if fixtureData[4] == True: #cleanSheetPast
            score += 4
        score -= fixtureData[3] * FACTORS[11] #opponentGoalsPast
        score += playerData[4] * FACTORS[12] #saves
        score += playerData[0] * FACTORS[13] #goals
        score += playerData[1] * FACTORS[14] #assists
        score -= playerData[2] * FACTORS[15] #yellow cards
        score -= playerData[3] * FACTORS[16] #red cards
    else:
        score += playerData[0] * FACTORS[17] #goals
        score += playerData[1] * FACTORS[18] #assists
        score -= playerData[2] * FACTORS[19] #yellow cards
        score -= playerData[3] * FACTORS[20] #red cards
    
    score += fixtureData[2] * FACTORS[21] #teamGoalsPast
    if fixtureData[1] == True: #homeNow
        score += FACTORS[22]
    if fixtureData[0] < 0: #difficultyDiffNow
        score -= fixtureData[0] ** 2 #FACTORS[23] #because we square the difficultyDiffNow, we need to check if the value was negative to appropriately add or subtract the score
    else:
        score += fixtureData[0] ** 2 #FACTORS[24] 

    return score
    
    
def getPlayerDataForGameweek(player, playerFixtures, gwFixture):
    homeNow = False
    if gwFixture['team_h'] == player['team']:
        opponentTeam = gwFixture['team_a']
        homeNow = True
    else:
        opponentTeam = gwFixture['team_h']
    
    playerTeamPastResult = getPastDataFromFixture(player['team'], opponentTeam, playerFixtures)
    playerData = []
    if playerTeamPastResult['stats'] != []:
        if homeNow == True:
            check = False
            goalsScored = playerTeamPastResult['stats'][0]['h']
            for item in goalsScored:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)  
            check = False
            assists = playerTeamPastResult['stats'][1]['h']
            for item in assists:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
            check = False
            yellowCards = playerTeamPastResult['stats'][5]['h']
            for item in yellowCards:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
            check = False
            redCards = playerTeamPastResult['stats'][6]['h']
            for item in redCards:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
            check = False
            saves = playerTeamPastResult['stats'][7]['h']
            for item in saves:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
        else:
            check = False
            goalsScored = playerTeamPastResult['stats'][0]['a']
            for item in goalsScored:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)  
            check = False
            assists = playerTeamPastResult['stats'][1]['a']
            for item in assists:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
            check = False
            yellowCards = playerTeamPastResult['stats'][5]['a']
            for item in yellowCards:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
            check = False
            redCards = playerTeamPastResult['stats'][6]['a']
            for item in redCards:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
            check = False
            saves = playerTeamPastResult['stats'][7]['a']
            for item in saves:
                if item['element'] == player['id']:
                    playerData.append(item['value'])
                    check = True
            if check == False:
                playerData.append(0)
    else:
        playerData = [0, 0, 0, 0, 0]

    return playerData


def getFixtureData(playerTeam, gwFixture, playerFixtures):
    homeNow = False
    if gwFixture['team_h'] == playerTeam:
        opponentTeam = gwFixture['team_a']
        difficultyDiffNow = gwFixture['team_h_difficulty'] - gwFixture['team_a_difficulty'] #positive means that the player's team should be stronger than the opponent
        homeNow = True #for this coming gw
    else:
        opponentTeam = gwFixture['team_h']
        difficultyDiffNow = gwFixture['team_a_difficulty'] - gwFixture['team_h_difficulty'] #positive means that the player's team should be stronger than the opponent

    playerTeamPastResult = getPastDataFromFixture(playerTeam, opponentTeam, playerFixtures)
    if playerTeamPastResult['stats'] != []:
        if homeNow == True:
            teamGoalsPast = playerTeamPastResult['team_a_score']
            opponentGoalsPast = playerTeamPastResult['team_h_score']
        else:
            teamGoalsPast = playerTeamPastResult['team_h_score']
            opponentGoalsPast = playerTeamPastResult['team_a_score']

        if opponentGoalsPast == 0:
            cleanSheetPast = True
        else:
            cleanSheetPast = False

        return [difficultyDiffNow, homeNow, teamGoalsPast, opponentGoalsPast, cleanSheetPast]
    else:
        return [difficultyDiffNow, homeNow, 0, 0, False]


def getPastDataFromFixture(playerTeam, opponentTeam, playerFixtures):
    for fixture in playerFixtures:
        if fixture['team_h'] == playerTeam and fixture['team_a'] == opponentTeam:
            return fixture
        if fixture['team_h'] == opponentTeam and fixture['team_a'] == playerTeam:
            return fixture


def getMyTeamFromID(teamID):
    myTeam = []
    for id in teamID:
        for player in LISTOFPLAYERS:
            if player['id'] == id:
                myTeam.append(player)
                break
    return myTeam


main()