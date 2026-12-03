# Held-out task sets of unseen partitions

## pi0_libero
- run_1: ['task_4', 'task_5', 'task_7']
- run_2: ['task_0', 'task_4', 'task_5']
- run_3: ['task_4', 'task_5', 'task_7']
- run_1 ∩ run_2: 2 shared ['task_4', 'task_5']
- run_1 ∩ run_3: 3 shared ['task_4', 'task_5', 'task_7']  **IDENTICAL**
- run_2 ∩ run_3: 2 shared ['task_4', 'task_5']

## openvla_libero
- run_1: ['task_4', 'task_5', 'task_7']
- run_2: ['task_4', 'task_5', 'task_7']
- run_3: ['task_0', 'task_1', 'task_3']
- run_1 ∩ run_2: 3 shared ['task_4', 'task_5', 'task_7']  **IDENTICAL**
- run_1 ∩ run_3: 0 shared []
- run_2 ∩ run_3: 0 shared []

## groot_robocasa
- run_1: ['CloseDoubleDoor', 'CoffeePressButton', 'OpenDoubleDoor', 'PnPCounterToMicrowave', 'TurnOffSinkFaucet', 'TurnOnSinkFaucet', 'TurnSinkSpout']
- run_2: ['OpenDoubleDoor', 'PnPCabToCounter', 'PnPCounterToCab', 'PnPStoveToCounter', 'TurnOffMicrowave', 'TurnOnSinkFaucet', 'TurnSinkSpout']
- run_3: ['CoffeeSetupMug', 'OpenDrawer', 'PnPMicrowaveToCounter', 'PnPStoveToCounter', 'TurnOffMicrowave', 'TurnOnStove', 'TurnSinkSpout']
- run_1 ∩ run_2: 3 shared ['OpenDoubleDoor', 'TurnOnSinkFaucet', 'TurnSinkSpout']
- run_1 ∩ run_3: 1 shared ['TurnSinkSpout']
- run_2 ∩ run_3: 3 shared ['PnPStoveToCounter', 'TurnOffMicrowave', 'TurnSinkSpout']

## pi05_robocasa
- run_1: ['CloseDoubleDoor', 'CoffeeServeMug', 'OpenDoubleDoor', 'OpenSingleDoor', 'PnPCabToCounter', 'TurnOffMicrowave']
- run_2: ['CoffeePressButton', 'CoffeeServeMug', 'OpenDoubleDoor', 'PnPCabToCounter', 'PnPStoveToCounter', 'TurnSinkSpout']
- run_3: ['CloseSingleDoor', 'OpenDrawer', 'OpenSingleDoor', 'PnPCounterToCab', 'PnPMicrowaveToCounter', 'TurnOnSinkFaucet']
- run_1 ∩ run_2: 3 shared ['CoffeeServeMug', 'OpenDoubleDoor', 'PnPCabToCounter']
- run_1 ∩ run_3: 1 shared ['OpenSingleDoor']
- run_2 ∩ run_3: 0 shared []

