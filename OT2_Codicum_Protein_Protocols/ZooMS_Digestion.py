################################
### ZooMS Digestion protocol ###
################################

## Author Jonas Greve Lauritsen
## Protocol for the combined extraction of DNA and RNA. No nuclease step is active here.

############################

#### Package loading ####
from opentrons import protocol_api, types # type: ignore
from math import *


#### User Input Parameters ###
def add_parameters(parameters):

    ## Number of samples included.
    parameters.add_int(
        variable_name = "sample_count",
        display_name = "Sample count",
        description = "Number of input DNA samples.",
        default = 48,
        minimum = 8,
        maximum = 48
    )
    
    # ## On deck incubation
    # parameters.add_bool(
    #     variable_name = "on_deck_incubation",
    #     display_name = "On-Deck Incubation",
    #     description = "If true, Script performs an On-deck Incubation.",
    #     default = True
    # )

    ## Tube type
    parameters.add_str(
        variable_name="tube_type",
        display_name="",
        choices=[
            {"display_name": "2.0 mL Eppendorf Tube", "value": "2.0 mL Eppendorf Tube"},
            {"display_name": "1.5 mL Eppendorf Tube", "value": "1.5 mL Eppendorf Tube"},
            {"display_name": "2.0 ml Screwcap", "value": "2.0 ml Screwcap"}
        ],
        default = "2.0 mL Eppendorf Tube",
    )

    ## Select between Protein and Protein+DNA 
    parameters.add_str(
        variable_name="fraction",
        display_name="",
        choices=[
            {"display_name": "Protein", "value": "Protein"},
            {"display_name": "Protein + DNA (Separate)", "value": "Protein-DNA"}
        ],
        default = "Protein",
    )

    parameters.add_str(
    variable_name="start_well_storage_PCRplate",
    display_name="Start well for PCR plate",
    description="Select the first well position in the 96-well plate.",
    choices=[
        {"display_name": well, "value": well}
        for row in "ABCDEFGH"
        for well in [f"{row}{col}" for col in range(1, 13)]
    ],
    default="A1",
)


#### Meta Data ####
metadata = {
    'protocolName': 'ZooMs - Singlechannel Peptide Digestion',
    'apiLevel': '2.27',
    'robotType': 'OT-2',    
    'author': 'Jonas Lauritsen <jonas.lauritsen@sund.ku.dk>',
    'description': "ZooMs peptide sample preparation for MALDI-TOF spotting."}


#### Protocol Script ####
def run(protocol: protocol_api.ProtocolContext):
    
    #### Loading Protocol Runtime Parameters ####
    Sample_Number = protocol.params.sample_count
    # OnDeck_Incubation = protocol.params.on_deck_incubation
    Tube_Type = protocol.params.tube_type
    Fraction = protocol.params.fraction
    Start_Well_PCRplate = protocol.params.start_well_storage_PCRplate
        

    #### Preparing Run parameters



    #### LABWARE SETUP ####
    ## Smart labware
    ## Temp shake module
    # if OnDeck_Incubation == True:
    #     ## HeaterShaker = protocol.load_module("heaterShakerModuleV1",1)
    #     OnDeck_Incubation = False
        

    ## Eppendorf Racks for AmBicd solution and sample tubes
    Buffer_Rack = protocol.load_labware('opentrons_15_tuberack_falcon_15ml_conical',4)
    AmbicTrypsin_Solution = Buffer_Rack["A1"]
    Termination_Solution = Buffer_Rack["A2"]
    


    ## Samples
    ## Select tube type
    TUBE_RACKS = {
        "2.0 mL Eppendorf Tube": "opentrons_24_tuberack_eppendorf_2ml_safelock_snapcap",
        "1.5 mL Eppendorf Tube": "opentrons_24_tuberack_eppendorf_1.5ml_safelock_snapcap",
        "2.0 ml Screwcap": "opentrons_24_tuberack_generic_2ml_screwcap",
    }
    rack_load_name = TUBE_RACKS.get(Tube_Type)
    if rack_load_name is None:
        raise ValueError(f"Unsupported tube type: {Tube_Type}")
    
    Sample_Rack1 = protocol.load_labware(rack_load_name, 1)
    sample_wells = Sample_Rack1.wells()[:min(Sample_Number, 24)]

    if Sample_Number > 24:
        Sample_Rack2 = protocol.load_labware(rack_load_name, 2)
        sample_wells += Sample_Rack2.wells()[:Sample_Number - 24]
     


    ## Output format plates
    Elution_plate_Protein = protocol.load_labware('biorad_96_wellplate_200ul_pcr', 3) ## Output plate; selected via 
    if Fraction == "Protein-DNA":
        Elution_plate_DNA = protocol.load_labware('biorad_96_wellplate_200ul_pcr', 6)
    Start_Index_Protein = Elution_plate_Protein.wells().index(Elution_plate_Protein.wells_by_name()[Start_Well_PCRplate])


    ## Load Liquid/ Well Labeling
    ## Buffer Liquids
    AmbicSolutionLiquid = protocol.define_liquid(name = "AmbicTrypsin_Solution", description = "Trypsin Digestion Buffer",display_color = "#FF6200")
    Buffer_Rack.load_liquid(wells = ['A1'], volume = (Sample_Number*76*1.1) , liquid = AmbicSolutionLiquid) #10 % Overage
    
    TerminationSolutionLiquid = protocol.define_liquid(name = "TerminationSolution", description = "Termination Solution",display_color = "#0011FF")
    Buffer_Rack.load_liquid(wells = ['A2'], volume = (Sample_Number*1.5*1.1) , liquid = TerminationSolutionLiquid) #10 % Overage
    

    ## Sample Liquid load
    SampleLiquid = protocol.define_liquid(name = "Sample", description = "Sample matriale for Digestion", display_color = "#FF00F2")

    if Sample_Number <= 24:
        Sample_Rack1.load_liquid(wells = Sample_Rack1.wells()[0:Sample_Number], volume = 10, liquid = SampleLiquid)

    else:
        Sample_Rack1.load_liquid(wells = Sample_Rack1.wells()[0:Sample_Number], volume = 10, liquid = SampleLiquid)
        Sample_Rack2.load_liquid(wells = Sample_Rack2.wells()[0:(Sample_Number-24)], volume = 10, liquid = SampleLiquid)



    #### Tip racks ####
    tiprack_200_1 = protocol.load_labware('opentrons_96_filtertiprack_200ul',8)
    tiprack_200_2 = protocol.load_labware('opentrons_96_filtertiprack_200ul',9)
    tiprack_200_3 = protocol.load_labware('opentrons_96_filtertiprack_200ul',10)
    tiprack_20_1 = protocol.load_labware('opentrons_96_filtertiprack_20ul',7) 
    
    
    #### PIPETTE SETUP ####
    p200 = protocol.load_instrument('p300_single_gen2', mount = 'right', tip_racks = ([tiprack_200_1,tiprack_200_2,tiprack_200_3])) 
    #p20 = protocol.load_instrument('p20_single_gen2', mount = 'left', tip_racks = ([tiprack_20_1]))
    #m20 = protocol.load_instrument('p20_multi_gen2', mount = 'left', tip_racks = ([tiprack_20_1]))



    ############################### Lab Work Protocol ###############################
    ## The instructions for the robot to execute.
    protocol.comment("STATUS: Digestion begun")
    protocol.set_rail_lights(True)
    protocol.pause("ACTION: Verify all tubes are uncapped. Presse 'Resume' when confirmed.")

    
    #### Sample material resuspenssion ####
    ## Transfer Trypsin Digestion buffer to samples
    p200.transfer(volume = 76, source = AmbicTrypsin_Solution, dest = sample_wells, rate = 0.8, new_tip = 'always', mix_after = (5,40))
    

    #### Incubation settings
    # if OnDeck_Incubation == True:
    #     ## Incubation on deck- 4 hours
    #     protocol.comment("STATUS: Incubation begun")
    #     protocol.delay(14400)        

    # if OnDeck_Incubation == False:
        ## Incubation off deck - 4 hours
    protocol.pause("ACTION: Remove tubes to do off deck incubation. Press RESUME once tubes have incubated, spun down, and place into rack again. Remember the order.") 


    #### Termination Reaction ####
    ## Add termination solution
    p200.transfer(volume = 1, source = Termination_Solution, dest = sample_wells, rate = 0.8, new_tip = 'always', mix_after = (5,40)) ## P20 pipette outside of range.


    #### Transfer terminated samples to elution plates for protein and DNA
    ## Reduce flowrate
    p200.flow_rate.aspirate = 20 

    ## Transfer each terminated sample to a new plate.
    for i in range(Sample_Number):

        ## Select position
        if i < 24:
            Sample_Position = Sample_Rack1.wells()[i]
        else:
            Sample_Position = Sample_Rack2.wells()[i-24]

        ## Transfer 
        for k in range(3):
            p200.pick_up_tip()
            
            ## Aspirated Digested sample
            p200.aspirate(volume = 75, location = Sample_Position.bottom(z = 5), end_location = Sample_Position.bottom(z = 1))
            p200.touch_tip()

            ## Elute Material to Protein.
            if Fraction == "Protein":
                p200.dispense(volume = 75, location = Elution_plate_Protein.wells()[Start_Index_Protein+i])
            
            ## Elute Material to Protein and DNA. 
            elif Fraction == "Protein-DNA":
                p200.dispense(volume = 25, location = Elution_plate_Protein.wells()[Start_Index_Protein+i])
                p200.dispense(volume = 50, location = Elution_plate_DNA.wells()[Start_Index_Protein+i])

            p200.drop_tip(alternate_drop_location = True)
        

    ## Protocol ended
    protocol.comment("Samples Digesition Terminated")



    #### Protocol finished ####
    protocol.set_rail_lights(False)
    protocol.comment("STATUS: Protocol Completed.")
