import os
import json

inputFile = 'input-test.txt'
queue = {}
alertList = []

def verifyData():
    if os.path.exists(inputFile):
        inputData(inputFile)
    else:
        print(f"File {inputFile} doesn't exist")

def inputData(inputFile):
    dataList = []

    with open(inputFile, 'r') as file:
        inputData = file.read()

        splitData = inputData.split('\n')
        
        for row in splitData:
            data = row.split('|')
            dataList.append(data)

    for data in dataList:
        addDataQueue(data)


def addDataQueue(data):
    timestamp =  data[0]
    satelliteId = data[1]
    redHighLimit = data[2]
    redLowLimit = data[5]
    rawValue = data[6]
    component = data[7]
    
    # Adds qualifying events to queue
    if (component == 'BATT' and float(redLowLimit) > float(rawValue)) or (component == 'TSTAT' and float(redHighLimit) < float(rawValue)):
        if satelliteId not in queue:
            queue[satelliteId] = {component:[timestamp]}
        else:
            if component not in queue[satelliteId]:
                queue[satelliteId][component] = [timestamp]
            else:
                queue[satelliteId][component].append(timestamp)
    else:
        return
    
    # Checks if 3 events are within timeframe, if not remove oldest
    if len(queue[satelliteId][component]) == 3: 
        if timeCheck(queue[satelliteId][component][0], queue[satelliteId][component][2]) == True:
            if component == 'BATT':
                getAlert(satelliteId, 'RED LOW', component, queue[satelliteId][component][0])
            elif component == "TSTAT":
                getAlert(satelliteId, 'RED HIGH', component, queue[satelliteId][component][0])
        else:
            queue[satelliteId][component].pop(0)

# Checks time difference between timestamps in minutes returns True if within 5 minutes
def timeCheck(time1, time2):   
    dateDiff = int(time2.split(' ')[0]) - int(time1.split(' ')[0])
    hourDiff = int(time2.split(' ')[1].split(':')[0]) - int(time1.split(' ')[1].split(':')[0])
    minuteDiff = int(time2.split(' ')[1].split(':')[1]) - int(time1.split(' ')[1].split(':')[1])
    secondDiff = float(time2.split(' ')[1].split(':')[2]) - float(time1.split(' ')[1].split(':')[2])
    
    timeDiffSec = ((float(dateDiff)*86400) + (float(hourDiff)*3600) + (float(minuteDiff)*60) + float(secondDiff))
    timeDiffMin = timeDiffSec/60
    if (timeDiffMin < 5 and timeDiffMin >= 0) or (-timeDiffMin > -5 and -timeDiffMin <= 0):
        return True
    else:
        return False

def getAlert(id, severity, component, time):
    alert = {"satelliteId":id, "severity":severity, "component":component, "timestamp":formatTime(time)}
    alertList.append(alert)

# Reformat date from yyyymmdd hh:mm:ss.sss to yyyy-mm-ddThh:mm:ss.sssZ
def formatTime(timestamp):
    date = timestamp.split(' ')[0]
    time = timestamp.split(' ')[1]

    isoFormatDate = date[0] + date[1] + date[2] + date[3] + '-' + date[4] + date[5] + '-' + date[6] + date[7] + 'T' + time + 'Z'
    
    return isoFormatDate

def main():
    verifyData()
    print(json.dumps(alertList, indent=2))
    
if __name__ == "__main__":
    main()
