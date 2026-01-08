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
#  'password': '<#LucAIpipTeam15>',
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
TEAMS = {1: 'Arsenal', 2: 'Aston Villa', 3: 'Bournemouth', 4: 'Brentford', 5:'Brighton', 6:'Chelsea', 7:'Crystal Palace', 8:'Everton', 9:'Fulham', 10:'Ipswich', 11:'Leicester', 12:'Liverpool', 13:'Man City', 14:'Man Utd', 15:'Newcastle', 16:"Nott'm Forest", 17:'Southampton', 18:'Spurs', 19:'West Ham', 20:'Wolves'}

FACTORS = [7.8799006833180165, 6.808416600453323, 12.934211019095011, 1.786340559532422, 9.212893555249728, 70, 1, 2.7290472189962367, 5.596495162576848, 2.1511132749677992, 8.54156691424764, 3.212500915389435, 2.9911333471597668, 7.793263350640885, 15.507346193715723, 4.374272557591497, 4.541212244884239, 26.295910423689207, 9.476087918745689, 3.586512402090775, 3.258516235364287, 4.601373258786549, 11.017045799577204, 1, 1, 13.730400321926705, 3.512653574240845]      
         
TOPSTARPLAYERCOST = 75        
                                                                                                            # ^^^was 3.8174425958445894
playerScores = []

def main():
    global GAMEWEEK
    global FACTORS
    #have the algorithm make a prediction for when it wants to play the wildcard, free hit, bench boost, and triple captain and do it first
    #doing it first will allow the algorithm to do less work, as it'll know if it needs to make a new team or not

    GAMEWEEK = int(input('What gameweek is next? (1-38) '))  #gets the gameweek (-1 is for the offset)
    
    starPlayerAmount = 3
    if input('Create a team? (y/n) ') == 'y':
        myTeamStuff = createTeam(1000, starPlayerAmount, 2, 5, 5, 3)
        myTeam = myTeamStuff[0]
        print()
        print('Your team:')
        for player in myTeam:
            print(player['web_name'], player['id'], TEAMS[player['team']])
        
        # chips = lookForChips(myTeam, starPlayerAmount, myTeamStuff[1], 0)
        # print()
        # print('Chips:')
        # print(f'Triple Captain: {chips[0]["web_name"]} in gw {chips[2]}')
        # print(f'Bench Boost in gw {chips[5]}')
        # print(f'Free Hit in gw {chips[8]}')
         
    else:   
        bankInput = 10*float(input('How much money is in the bank? ')) #gets the amount of money in the bank
        transfersLeft = int(input('How many transfers do you have left? ')) #gets the amount of transfers left
        
        myTeamID = [381, 119, 82, 1, 253, 106, 226, 257, 256, 373, 668, 21, 136, 178, 217]    
        myTeam = getMyTeamFromID(myTeamID)

        # chips = lookForChips(myTeam, starPlayerAmount, bankInput, transfersLeft)
        # print()
        # print('Chips:')
        # print(f'Triple Captain: {chips[0]["web_name"]} in gw {chips[2]}')
        # print(f'Bench Boost in gw {chips[5]}')
        # print(f'Free Hit in gw {chips[8]}')

        print()
        print('Your team:')
        for player in myTeam:
            print(player['web_name'], player['id'], TEAMS[player['team']])
        print()
        print("The worst players (excluding stars) are: ")
        worstPlayerList = getWorstPlayers(myTeam, starPlayerAmount, [1, 3, 5]) #gets the worst players in the team ordered from worst to best excluding the star players
        for group in worstPlayerList:
            print(group[0]['web_name'], end = " ")
        print()
        print()

        print("The worst star players are: ")
        worstStarPlayerList = getWorstPlayers(myTeam, 0, [2, 3] , starPlayerAmount) #gets the worst star players in the team ordered from worst to best
        for group in worstStarPlayerList:
            print(group[0]['web_name'], end = " ")
        print()
        print()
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
    bestScore = -9999999999999999
    bestTeamBench = []
    bestTeamBenchScore = 0
    bestConfig = []
    for config in configs:
        teamStuff = getGWTeam(config, myTeam, starPlayerAmount) #team, bench, score, benchScore, bestPlayer, bestPlayerScore, secondBestPlayer, secondBestPlayerScore, config
        teamScore = teamStuff[2]
        team = teamStuff[0]
        # print(f'The score of the team for config {config} is {teamScore}')
        if teamScore > bestScore:
            bestScore = teamScore
            bestTeam = team
            bestTeamBench = teamStuff[1]
            bestTeamBenchScore = teamStuff[3]
            bestConfig = teamStuff[8]

    print()
    print('Best team: for gameweek', GAMEWEEK)
    print('config:', bestConfig)
    print()
    for player in bestTeam:
        if player['element_type'] == 1:
            print(f'GK: {player["web_name"]}, {player["id"]}')
    for player in bestTeam:
        if player['element_type'] == 2:
            print(f'D: {player["web_name"]}, {player["id"]}')
    for player in bestTeam:
        if player['element_type'] == 3:
            print(f'M: {player["web_name"]}, {player["id"]}')
    for player in bestTeam:
        if player['element_type'] == 4:
            print(f'F: {player["web_name"]}, {player["id"]}')
    for player in bestTeamBench:
        print(f'Bench: {player["web_name"]}, {player["id"]}, {player["status"]}')

    print()
    print(f'The capitain is {teamStuff[4]["web_name"]} with a score of {teamStuff[5]}')
    print(f'The vice capitain is {teamStuff[6]["web_name"]} with a score of {teamStuff[7]}')
    print()
    print(f'The score of the team is {bestScore}')
    print(f'The score of the bench is {bestTeamBenchScore}')

    # chips = lookForChips(myTeam, starPlayerAmount, bankInput)
    # print()
    # print('Chips:')
    # print(f'Triple Captain: {chips[0]["web_name"]} in gw {chips[2]}')
    # print(f'Bench Boost in gw {chips[5]}')
    # print(f'Free Hit in gw {chips[8]}')

    print()
    lisst = []
    for player in LISTOFPLAYERS:
        score = getPlayerScore(player, [1, 2, 3, 4, 5], 5)
        lisst.append([player['web_name'], score])
    lisst = sorted(lisst, key=lambda x: x[1], reverse=True)
    for i in range(30):
        print(f'{i+1}. {lisst[i][0]}: {lisst[i][1]}')

    for player in LISTOFPLAYERS:
        if player["web_name"] == "Strand Larsen":
            print(player['id'], print(player['team']))
   

def lookForChips(myTeam, starPlayerAmount, bankInput):
    global GAMEWEEK
    team = []
    for player in myTeam:
        team.append(player)

    bestBench = []
    bestBenchScore = 0
    bestBenchGW = 0

    bestCapitain = ''
    bestCapitainScore = 0
    bestCapitainGW = 0

    lowestTeamScore = 99999999999
    lowestTeam = []
    bestFreeHitGW = 0

    transfersLeft = 0

    for i in range(GAMEWEEK, 39):
        print(f'Checking GW {i}: with {transfersLeft}')
        if i != GAMEWEEK:
            #TODO may need to change the factors that are being used here
            worstPlayerList = getWorstPlayers(team, starPlayerAmount, [1, 5]) #gets the worst players in the team ordered from worst to best excluding the star players
            worstStarPlayerList = getWorstPlayers(team, 0, [1, 5], 3) #gets the worst star players in the team ordered from worst to best
            replacementPlayers = getTransferPlayer(worstPlayerList, team, transfersLeft, bankInput, 0, [1, 5]) #gets the best player to replace the worst player, 
            replacementStarPlayers = getTransferPlayer(worstStarPlayerList, team, transfersLeft, bankInput, 0, [1, 5]) #gets the best player to replace the worst star player
            toReplace = choosePlayersToReplace(replacementPlayers, replacementStarPlayers, transfersLeft, bankInput)   
            if toReplace != []:
                print(transfersLeft)
                print(len(toReplace))
                for group in toReplace:
                    print(f'Replacing {group[1]["web_name"]} with {group[0]["web_name"]} because they have a score diff of {group[2]}')
                    team.remove(group[1])
                    team.append(group[0])
                    transfersLeft -= 1
            else:
                print('Not transfering anyone')
        if transfersLeft < 2:
            transfersLeft += 1
        
        #TODO so it seems like that the problem with the chips is that the predicted scores score uses player data from the player's past games against the
        #team that they are playing against. Since they have not played against the team before, these stats are all 0. 
        #I need to figure out a way to measure how well someone will do in the game based on their stats.

        for player in team: #for 3xc
            playerScore = getPlayerScore(player, [1, 5], 1)
            # print(f'player: {player["web_name"]} has a score of {playerScore}')
            if playerScore > bestCapitainScore:
                print(f"{player['web_name']} are the new best capitain")
                bestCapitainScore = playerScore
                bestCapitain = player
                bestCapitainGW = i
        
        #to find the best team for that gameweek
        configs = [
            [1, 4, 3, 3],
            [1, 3, 4, 3],
            [1, 4, 4, 2],
            [1, 3, 5, 2],
            [1, 5, 4, 1],
            [1, 4, 5, 1],
            [1, 5, 3, 2],
        ]
        bestTeamBench = []
        bestTeamBenchScore = 0
        bestTeamScore = 0
        for config in configs:
            teamStuff = getGWTeam(config, team, starPlayerAmount) #team, bench, score, benchScore, bestPlayer, bestPlayerScore, secondBestPlayer, secondBestPlayerScore, config
            teamScore = teamStuff[2]
            if teamScore > bestTeamScore:
                bestTeamScore = teamScore
                bestTeamBench = teamStuff[1]
                bestTeamBenchScore = teamStuff[3]

        #TODO the problem here is that as the gameweeks go on, the team will get better and better based on the current stats of the current gw, so the bench will always get better
        #and better as gw go on. This is the same for the free hit, bc the team will be at it's worse on the current gw.
        
        
        # print(f'The score of the bench for gw {i} is {bestTeamBenchScore}')
        # if bestTeamBenchScore > bestBenchScore: #checks if the bench of the best configuration for that gw is better than the best bench so far
        #     print('New best bench')
        #     bestBenchScore = bestTeamBenchScore
        #     bestBench = bestTeamBench
        #     bestBenchGW = i

        # print(f'The score of the team for gw {i} is {bestTeamScore}')
        # if bestTeamScore < lowestTeamScore: #checks if the team for the given gw is the worst so far
        #     print('New worst team (fh)')
        #     lowestTeamScore = bestTeamScore
        #     lowestTeam = team
        #     bestFreeHitGW = i
        
        #* exit = input('Continue? (y/n) ')
        print()
        
    return [bestCapitain, bestCapitainScore, bestCapitainGW, bestBench, bestBenchScore, bestBenchGW, lowestTeam, lowestTeamScore, bestFreeHitGW]

        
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
        playerScore = getPlayerScore(myTeam[i], [1, 3, 4, 5], 1) * FACTORS[25]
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
    # print(replacementPlayers)
    # print('*********************')
    # print(replacementStarPlayers)
    possibleTransferPlayers = []
    for player in replacementPlayers:
        possibleTransferPlayers.append(player)
    for player in replacementStarPlayers:
        possibleTransferPlayers.append(player)
    toReplace = []
    possibleTransferPlayers = sorted(possibleTransferPlayers, key=lambda x: x[2], reverse=True) #sorts the players by the score diff
    if possibleTransferPlayers != []:
        for i in range(transfersLeft):
            if len(possibleTransferPlayers) > i:
                bankInput = bankInput + possibleTransferPlayers[i][1]['now_cost']
                if possibleTransferPlayers[i][0]['now_cost'] <= bankInput:
                    toReplace.append(possibleTransferPlayers[i])
                    bankInput -= possibleTransferPlayers[i][0]['now_cost']

    return toReplace


def getTransferPlayer(worstPlayerList, myTeam, transfersLeft, bankInput, index, factors): 
    replacementPlayers = []
    for player in worstPlayerList: #there is the player and the player's score here
        # print(f'looking for a replacement for {player[0]["web_name"]}')
        if transfersLeft == 0:
            # print("No more transfers left")
            break
        # if index <= 3 and factors == [1, 3, 5]: #we don't want to replace the star players
        #     index += 1
        #     print("Star player")
        #     continue
        teamWithoutWorstPlayer = []
        for item in myTeam: #creates a temperary team without the worst player
            teamWithoutWorstPlayer.append(item)
        teamWithoutWorstPlayer.remove(player[0])
        playerCost = player[0]['now_cost']
        bankInput += playerCost #adds the cost of the player we are replacing back to the bank
        playerScore = player[1]
        unavailableTeams = getUnavailableTeams(teamWithoutWorstPlayer)
        # print(unavailableTeams)
        if factors == [2, 3]:
            possiblePlayers = getTopStarPlayers()
        else:
            possiblePlayers = getEveryoneElse(teamWithoutWorstPlayer)
        # print(f'length of possible players: {len(possiblePlayers)}')
        for newPlayer in possiblePlayers:
            # print(f'Checking {newPlayer["web_name"]}')
            exit = False
            for group in replacementPlayers: #this is to make sure that we don't replace a player with the same player
                if newPlayer == group[0]:
                    exit = True
                    break
            if exit == True:
                # print('exit 1')
                continue
            if newPlayer['status'] != 'a': #if the player is not available (meaning they are injured, suspended, etc.)
                # print('exit 2')
                continue
            if newPlayer['team'] in unavailableTeams: #if the player's team has too many players in our team
                # print('exit 3')
                continue
            if newPlayer == player[0]:
                # print('exit 4')
                break #this means that we can't find anyone better
            if newPlayer['now_cost'] <= bankInput: #if we can afford the player
                # print('exit 5')
                if newPlayer['element_type'] == player[0]['element_type']: #if the player is the same position as the player we are replacing
                    # print('exit 6')
                    if factors == [2, 3]: #if we are looking for a star player
                        # print('exit 7')
                        if newPlayer['now_cost'] > TOPSTARPLAYERCOST:
                            # print('exit 8')
                            # print(getPlayerScore(newPlayer, factors, 5) - playerScore)
                            if getPlayerScore(newPlayer, factors, 5) - playerScore > 10: 
                                # print('exit 9')
                                newPlayerScore = getPlayerScore(newPlayer, factors, 5)
                                replacementPlayers.append([newPlayer, player[0], newPlayerScore - playerScore])
                                transfersLeft -= 1
                                bankInput -= newPlayer['now_cost']
                                teamWithoutWorstPlayer.append(newPlayer)
                                # myTeam.append(newPlayer)
                                break  
                    else: #if we are looking for a regular player
                        # print('exit 10')
                        # print(getPlayerScore(newPlayer, factors, 5) - playerScore)
                        if getPlayerScore(newPlayer, factors, 5) - playerScore > 10: 
                            # print('exit 11')
                            newPlayerScore = getPlayerScore(newPlayer, factors, 5)
                            replacementPlayers.append([newPlayer, player[0], newPlayerScore - playerScore])
                            transfersLeft -= 1
                            bankInput -= newPlayer['now_cost']
                            teamWithoutWorstPlayer.append(newPlayer)
                            # myTeam.append(newPlayer)
                            break  
        index += 1        
        
    # print()
    # for thing in replacementPlayers:
    #     print(f'{thing[0]["web_name"]} replaces {thing[1]["web_name"]} with a score diff of {thing[2]}')
    return replacementPlayers


def getPlayerScore(player, factors, lookAheadAmount):
    global playerScores
    global GAMEWEEK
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
        score = -99999
    elif player['status'] == 'd':
        score = score / FACTORS[26]

    # if player['web_name'] == 'Saka':
    #     print(score, player['status'])

    return score


def getWorstPlayers(team, starPlayers, factors, ending = 15):
    # print(len(team))
    players = []
    for i in range(starPlayers, ending):
        playerScore = getPlayerScore(team[i], factors, 5) #this should look for the upcoming fixtures as well as the current fixtures
        players.append([team[i], playerScore])
        # print(team[i]['web_name'], playerScore)
    
    players = sorted(players, key=lambda x: x[1])
    return players


def createTeam(budget, starPlayersAmount, goalieAmount, defenderAmount, midfielderAmount, forwardAmount):
    myTeam = []
    playersNeeded = goalieAmount + defenderAmount + midfielderAmount + forwardAmount
    starPlayers = getTopStarPlayers()
    # print(starPlayers)
    unavailableTeams = []
    for i in range(starPlayersAmount): #top n star Players gets added to the team
        # print(starPlayers)
        unavailableTeams = getUnavailableTeams(myTeam)
        if starPlayers[i]['team'] in unavailableTeams:
            continue

        # print(budget, starPlayers[i]['now_cost'], playersNeeded, playersNeeded * 45, budget - starPlayers[i]['now_cost'] < playersNeeded * 45)
        # if budget - starPlayers[i]['now_cost'] < playersNeeded * 45:
        #     print("HJBHJKJ")
        #     continue
        myTeam.append(starPlayers[i])
        print(starPlayers[i]['web_name'], starPlayers[i]['now_cost'], starPlayers[i]['form'])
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
                    print(player['web_name'], player['now_cost'], player['form'])
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    goalieAmount -= 1
                if playerPosition == 2 and defenderAmount > 0:
                    print(player['web_name'], player['now_cost'], player['form'])
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    defenderAmount -= 1
                if playerPosition == 3 and midfielderAmount > 0:
                    print(player['web_name'], player['now_cost'], player['form'])
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    midfielderAmount -= 1
                if playerPosition == 4 and forwardAmount > 0:
                    print(player['web_name'], player['now_cost'], player['form'])
                    myTeam.append(player)
                    budget -= player['now_cost']
                    playersNeeded -= 1
                    forwardAmount -= 1
        
        if index == len(restOfPlayers) - 1:
            myTeam = []
            break
        print(budget, playersNeeded)
        index += 1
    
    if myTeam != []:
        print(f'Budget left: {budget}')
    else:
        print("Could not make a team!!! :(") #? TODO: use backtracking to get the algoritm to make any team

    return myTeam, budget


def getEveryoneElse(playersPicked):
    factors = [1, 3, 4, 5] #ppm, form, minutesPlayed, fixtures
    possiblePlayerScores = []
    for player in LISTOFPLAYERS:
        if player not in playersPicked and player['now_cost'] < TOPSTARPLAYERCOST:

            if player['status'] != 'a': #if the player is not available (meaning they are injured, suspended, etc.)
                continue
            if getPlayerMinutesPlayed(player) < (GAMEWEEK-1) * 62: #make sure that they play for a decent amount of time each gw
                continue
            playerScore = getPlayerScore(player, factors, 5)
            possiblePlayerScores.append([player, playerScore])
    
    possiblePlayerScores = sorted(possiblePlayerScores, key=lambda x: x[1], reverse=True)
    possiblePlayers = []
    for item in possiblePlayerScores:
        possiblePlayers.append(item[0])

    return possiblePlayers
            

def getTopStarPlayers():
    factors = [2, 3] #totalPoints, form
    possiblePlayers = []
    for player in LISTOFPLAYERS:
        playerScore = getPlayerScore(player, factors, 5)
        # print(player['web_name'], playerScore, player['now_cost'])
        if player['status'] != 'a':
            continue
        if player['now_cost'] >= TOPSTARPLAYERCOST and playerScore >= FACTORS[5]:
            possiblePlayers.append([player, playerScore])

    possiblePlayers = sorted(possiblePlayers, key=lambda x: x[1], reverse=True)
    # for player in possiblePlayers:
    #     print(player[0]['web_name'], player[1])
    players = []
    for player in possiblePlayers:
        players.append(player[0])

    return players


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
        # print(player['web_name'], playerData)
        # score += calculateFixtureScore(fixtureData, playerData, player)
        s = calculateFixtureScore(fixtureData, playerData, player)
        score += s
        # if player['id'] == 126:
        #     print(s, score)

    #TODO: function for team's form lately

    # print(player['web_name'], score)
    return score


def calculateFixtureScore(fixtureData, playerData, player):
    #playerData = [goals, assists, yellow cards, red cards, saves]
    #fixtureData = [difficultyDiffNow, homeNow, teamGoalsPast, opponentGoalsPast, cleanSheetPast]
    # print(playerData)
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
        score -= fixtureData[0] ** FACTORS[23] #because we square the difficultyDiffNow, we need to check if the value was negative to appropriately add or subtract the score
    else:
        score += fixtureData[0] ** FACTORS[24] 

    return score
    
    
def getPlayerDataForGameweek(player, playerFixtures, gwFixture):
    homeNow = False
    if gwFixture['team_h'] == player['team']:
        opponentTeam = gwFixture['team_a']
        homeNow = True
    else:
        opponentTeam = gwFixture['team_h']
    
    playerTeamPastResult = getPastDataFromFixture(player['team'], opponentTeam, playerFixtures)
    # print(player['web_name'], playerTeamPastResult)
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
        playerData = [0, 0, 0, 0, 0] #goals, assists, yellow cards, red cards, saves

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