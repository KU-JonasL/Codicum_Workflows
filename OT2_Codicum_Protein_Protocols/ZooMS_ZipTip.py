#################################
### Nucleic Acids Extraction protocol ###
#################################

## Author Jonas Greve Lauritsen
## Protocol for the combined extraction of DNA and RNA. No nuclease step is active here.

############################

#### Package loading ####
from opentrons import protocol_api, types # type: ignore
from math import *
# import subprocess 




#### Speaker functions 
# AUDIO_FILE_PATH = '/etc/audio/speaker-test.mp3' 
# def run_quiet_process(command): 
#     subprocess.check_output('{} &> /dev/null'.format(command), shell=True) 
# def test_speaker(): 
#     print('Speaker') 
#     print('Next\t--> CTRL-C')
#     try:
#         run_quiet_process('mpg123 {}'.format(AUDIO_FILE_PATH))
#     except KeyboardInterrupt:
#         pass
#         print()







#### User Input Parameters ###
def add_parameters(parameters):

    ## Number of samples included.
    parameters.add_int(
        variable_name = "sample_count",
        display_name = "Sample count",
        description = "Number of input DNA samples for ZipTipping.",
        default = 96,
        minimum = 8,
        maximum = 96
    )

    ## Input Format
    parameters.add_str(
        variable_name = "input_plate_type",
        display_name = "Sample well plate type",
        choices = [
            {"display_name": "PCR Plate (Skirted)", "value": "biorad_96_wellplate_200ul_pcr"},
            {"display_name": "PCR Plate (Aluminumblock)", "value": "opentrons_96_aluminumblock_generic_pcr_strip_200ul"}
            ],
        default="biorad_96_wellplate_200ul_pcr",
    )

    ## Conditioning Format
    parameters.add_str(
        variable_name = "condition_plate_type",
        display_name = "Condition plate type",
        choices = [
            {"display_name": "PCR Plate (Skirted)", "value": "biorad_96_wellplate_200ul_pcr"},
            {"display_name": "PCR Plate (Aluminumblock)", "value": "opentrons_96_aluminumblock_generic_pcr_strip_200ul"}
            ],
        default="biorad_96_wellplate_200ul_pcr",
    )


#### Meta Data ####
metadata = {
    'protocolName': 'ZooMs - Multichannel Peptide ZipTipping Extraction -#2',
    'apiLevel': '2.28',
    'robotType': 'OT-2',    
    'author': 'Jonas Lauritsen <jonas.lauritsen@sund.ku.dk>',
    'description': "ZooMs peptide ZipTipping sample preparation for MALDI-TOF spotting."}


#### Protocol Script ####
def run(protocol: protocol_api.ProtocolContext):

    #### Loading Protocol Runtime Parameters ####
    Sample_Number = protocol.params.sample_count
    Sample_Columns = ceil(Sample_Number/8)
    Input_Plate = protocol.params.input_plate_type
    Conditioning_Plate = protocol.params.condition_plate_type

    
    #### LABWARE SETUP ####
    #### Working plates ####
    SamplePlate = protocol.load_labware(Input_Plate, 1)
    WashSolutionDeepWell = protocol.load_labware('nest_96_wellplate_2ml_deep',2)
    ConditionSolutionPlate = protocol.load_labware(Conditioning_Plate,3)

    ## Waste
    Waste = protocol.load_labware("nest_96_wellplate_2ml_deep",5)
    #Waste = protocol.load_labware("nest_1_reservoir_195ml",5) ## 1 Channel reservoir as waste alternative.

        ## Plates in lab: 
        ## greiner_96_wellplate_340ul_chimney 
        ## nest_96_wellplate_2ml_deep - looks closest to the deepwell present.
        ## thermoscientificnunc_96_wellplate_2000ul


    #### Load Liquid/ Well Labeling ####
    ## Sample
    SampleLiquid = protocol.define_liquid(name = "Sample", description = "Sample matriale for Spotting", display_color = "#FF00F2")
    SamplePlate.load_liquid(wells = SamplePlate.wells()[0:Sample_Number], volume = (75), liquid = SampleLiquid) ## Exact sample volume to be confirmed.

    ## Washing
    WashSolution = protocol.define_liquid(name = "WashSolution", description = "Washing Solution Digestion Buffer", display_color = "#0004FF")
    WashSolutionDeepWell.load_liquid(wells = WashSolutionDeepWell.wells()[0:Sample_Number], volume = (100*4*1.1), liquid = WashSolution) #10 % Overage

    ## Conditioning
    ConditionSolution = protocol.define_liquid(name = "ConditionSolution", description = "Conditioning Solution", display_color = "#33FF00")
    ConditionSolutionPlate.load_liquid(wells = ConditionSolutionPlate.wells()[0:Sample_Number], volume = ((100*2+25)*1.1), liquid = ConditionSolution) #10 % Overage
    

    #### Tip racks ####
    ## ZipTips
    ZipRack = protocol.load_labware('piercetip_96_tiprack_100ul',4)

    #### PIPETTE SETUP ####
    m200 = protocol.load_instrument('p300_multi_gen2', mount='right', tip_racks=([ZipRack]))
    


    ############################### Lab Work Protocol ###############################
    ## The instructions for the robot to execute.
    protocol.comment(f"STATUS: ZipTipping Begun for {Sample_Number} samples.")
    protocol.set_rail_lights(True)
    
    ## Test speaker
    #test_speaker()
    
    
    #### Peptide Extraction ####
    ## Extraction
    for i in range(Sample_Columns):

        protocol.comment(f"STATUS: Column number {(i+1)} of {Sample_Columns} begun extracting.")
        Column_Number = i*8
        
        #### ZipTip preparation ####
        m200.pick_up_tip()
            
        ## Tip rinse conditioning solution
        for k in range(2):
            m200.aspirate(volume = 100, location = ConditionSolutionPlate.wells()[Column_Number], rate = 0.7)
            m200.dispense(volume = 100, location = Waste.wells()[Column_Number].top(z = -2), rate = 0.5)
            m200.touch_tip(location = Waste.wells()[Column_Number], v_offset = -2)

        ## Tip rinse washing solution
        for k in range(2):
            m200.aspirate(volume = 100, location = WashSolutionDeepWell.wells()[Column_Number].bottom(z = -1), rate = 0.7)
            m200.dispense(volume = 100, location = Waste.wells()[Column_Number].top(z = -2), rate = 0.5)
            m200.touch_tip(location = Waste.wells()[Column_Number], v_offset = -2)


        #### Sample resuspention ####
        m200.mix(repetitions = 20, volume = 60, location = SamplePlate.wells()[Column_Number], rate = 0.6)
        m200.aspirate(volume = 73, location = SamplePlate.wells()[Column_Number], rate = 0.7)
        m200.dispense(volume = 73, location = Waste.wells()[Column_Number].top(z = -2), rate = 0.5)
        m200.touch_tip(location = Waste.wells()[Column_Number], v_offset = -2)
 

        #### Sample washing ####
        ## Tip rinse washing solution
        for k in range(2):
            m200.aspirate(volume = 100, location = WashSolutionDeepWell.wells()[Column_Number].bottom(z = -2.0), rate = 0.7)
            m200.dispense(volume = 100, location = Waste.wells()[Column_Number].top(z = -2), rate = 0.5)
            m200.touch_tip(location = Waste.wells()[Column_Number], v_offset = -2)


        #### Elution in conditioning solution ####
        ## Elute sample material in condition solution
        m200.aspirate(volume = 5, location = ConditionSolutionPlate.wells()[Column_Number], rate = 0.7) 
        m200.mix(repetitions = 15, volume = 25, location = ConditionSolutionPlate.wells()[Column_Number], rate = 0.6)
        m200.aspirate(volume = 25, location = ConditionSolutionPlate.wells()[Column_Number], rate = 0.7)


        ## Return condition solution with sample to condition solution plate
        m200.dispense(volume = 25, location = ConditionSolutionPlate.wells()[Column_Number], rate = 0.5)


        #### Discard ZipTip ####
        m200.drop_tip(alternate_drop_location = True)



    #### Protocol finished ####
    protocol.set_rail_lights(False)
    protocol.comment("STATUS: Protocol Completed.")
