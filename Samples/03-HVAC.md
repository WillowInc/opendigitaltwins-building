# Digital Twin Samples - HVAC

HVAC includes scenarios where temperature control and comfort of spaces is being performed by a building management system (BMS) and/or individual equipment controllers. Use cases include energy optimization, demand response, automated and predictive maintenance, and increasing productivity by improving comfort.

At a fundamental level, HVAC systems exchange energy and move air and water to condition a space. However, the configuration of HVAC systems can vary widely based on the climate of a location, size of the building, age of the building, and many other factors. While the configurations are limitless, this example shows a common scenario of conditioning air using an Air Handling Unit.

## HVAC Multi-Room Zone

![HVAC-Example1](Images/HVAC-Example1.png)

1. An Air Handling Unit is one of the most complex equipment types to data model because it can come in many different configurations and be installed in many different scenarios. An Air Handling Unit has at least one inlet duct, conditions the air with cooling and heating elements, and sends the air out with at least one outlet duct. In this example, the conditioned air is sent to a Fan Powered Box which is a type of Terminal Unit. These equipment are connected via ductwork which is modeled using the isFedBy relationship. Not indicated on the relationship is the Supply Air substance which is being fed.

2. The Fan Powered Box conditions and regulates the air flow to the HVAC Zone space. The HVAC Zone is a core concept in the HVAC scenario. An HVAC Zone is a type of Space which has a boundary, generally aligns 1:1 with a Room, but can also be more granular or broader.

3. In this example, there are multiple Rooms within a single HVAC Zone. Because both Zones and Rooms are Spaces, we use the relationship isPartof to define the Rooms which are contained within the HVAC Zone.

4. In HVAC Systems, there is often a control network such as BACnet and controllers which host the control logic for the HVAC equipment. In this example, there is a single BACnet Controller which hosts both the HVAC Zone's Zone Air Temperature Sensor and the Fan Powered Box's Discharge Air Temperature Sensor. We use the hostedBy relationship to define which Capabilities the Controller manages.

5. Each Capability has a primary relationship to one or more Assets, Spaces, or Equipment Collections. We use the isCapabilityOf relationship to define which twin a Capability belongs to. The Zone Air Temperature Sensor describes the zone, so it is a capability of the HVAC Zone; the Discharge Air Temperature Sensor describes the box, so it is a capability of the Fan Powered Box. Zone air points are never capabilities of the unit which serves the zone - see Where Zone Air Points Belong below. By leveraging both the hostedBy and isCapabilityOf relationships, this provides the flexibility to accommodate scenarios where an Asset's Capabilities are hosted by separate Controllers as well as a Capability belonging to multiple entities.

## HVAC Multi-Zone Room

![HVAC-Example2](Images/HVAC-Example2.png)

1. In this example, we show the flexibility in a zone where there are multiple Zones within one Room. Because both Zones and Rooms are Spaces, we use the relationship isPartof.

2. The left HVAC Zone has a single Zone Air Temperature Sensor, which is a capability of the HVAC Zone. The Fan Powered Box which feeds it carries no zone air points of its own.

3. In some scenarios the controller of an equipment such as a Fan Powered Box has several zone temperature inputs, and logic in the controller averages them, or takes the minimum or maximum, to determine its control sequence. Those raw inputs may be modeled as Zone Air Temperature Sensors which are capabilities of the asset that physically hosts them, here the right Fan Powered Box.

4. The right HVAC Zone still carries exactly one Zone Air Temperature Sensor: the value the controller controls the zone to. When the connection solution does not calculate and emit that aggregate, the zone's sensor is calculated by the WillowTwin by performing an average function over the raw inputs (#3). A consumer reading the zone's temperature always finds one sensor on the zone, never the raw inputs.

## Where Zone Air Points Belong

Every example in this document follows the same rule for zone air sensors and setpoints, whatever equipment serves the zone. The rule matters because an HVAC Zone has one temperature control loop, and a rules engine reading a zone point through the HVAC Zone expects to find exactly one.

1. Zone air points are capabilities of the HVAC Zone, never of the terminal unit, chilled beam, fan coil, box or duct heater which serves it. This covers the Zone Air Temperature Sensor, the Zone Air Humidity Sensor, and every Zone Air Temperature Setpoint in use (Occupied, Unoccupied, Standby, Effective, Active, Target), and the equivalent zone humidity and CO2 points.

2. The HVAC Zone carries one of each. One zone, one loop, one Zone Air Temperature Sensor and one of each setpoint. Where several units serve the zone, they share those points through the zone; none of them carries a copy.

3. The unit keeps the points which describe the unit: discharge air temperature, discharge airflow and airflow setpoints, damper position, fan run state. These stay capabilities of the unit, hosted by its controller as usual. Reheat and heating level and stage points, such as the Reheat Level State, are capabilities of the unit's Reheat Coil or Heating Coil, and valve position points are capabilities of the valve which feeds that coil, as shown in Asset Components, Coil and Valve Points.

4. Where a controller has several physical zone temperature inputs, the zone's single sensor is the value the controller controls to, or a calculated aggregate of the inputs where the controller does not emit one. The raw inputs may still be modeled as Zone Air Temperature Sensors, as capabilities of the asset which physically hosts them, so that each reading is kept; they are not capabilities of the HVAC Zone. HVAC Multi-Zone Room above shows this.

5. A unit upstream of the one which feeds the zone, for example an Air Handling Unit above a VAV Box, a CAV Box above an Active Chilled Beam or a VAV Box above a Duct Heater, has no relationship to the zone and carries no zone air points. Its zone is reached through the units it feeds.

## HVAC Basic Relationships with Level

![HVAC-Example3](Images/HVAC-Example3.png)

1. In this example, we show a scenario where it is not known which rooms are being conditioned by individual HVAC equipment, but it is known that the equipment is conditioning the 1st Floor. We establish the isPartOf relationship directly from the HVAC Zone to the Level. This is common when discovering HVAC equipment via a BMS connection but not having HVAC floor plans or not wanting to establish room-level fidelity.

2. The Fan Powered Box is located on the same floor that it is conditioning which is indicated by the locatedIn relationship.

3. Rooftop Units commonly condition spaces that are not on the same level in which they are located. The Rooftop Unit here is located on the Roof but conditions the 1st Floor.

4. Each HVAC Zone carries its own Zone Air Temperature Sensor and Zone Air Temperature Setpoint as capabilities of the HVAC Zone. Neither the Fan Powered Box nor the Rooftop Unit carries zone air points, whichever level it is located on - see Where Zone Air Points Belong above.

## HVAC Pressurization Zone

![HVACPressurizationZone-Example1](Images/HVACPressurizationZone-Example1.png)

1. In this example, we show how to configure an HVAC Pressurization Zone which is a type of HVAC zone whose control is setup to maintain a positive or negative pressure. These are commonly used in critical spaces such as laboratory and healthcare rooms which prevent the spread of contaminants in or out of spaces. These spaces often also have different ventilation requirements than standard occupiable HVAC zones. The HVAC Pressurization Zone isPartOf a Room just as a typical HVAC Zone would be configured.

2. The isFedBy relationships indicated the direction of the airflow. The Supply VAV Airflow Control Valves bring fresh air into the space while the General/Fume Exhaust VAV Airflow Control Valves exhaust air out of the space. Where some of the air leaving the space is returned to the air handling unit instead of exhausted, a Return VAV Airflow Control Valve isFedBy the zone in the same way, with the ReturnAir substance. Its airflow counts with the exhaust as air leaving the space. The airflow points of each valve are capabilities of that valve.

3. Ventilation Hoods, such as Fume Hoods or Biological Safety Cabinets, may also be located in the space, in which case the zone first feeds the hood, which then feeds its Fume Exhaust VAV Airflow Control Valve. A Biological Safety Cabinet is a sibling of the Fume Hood under Ventilation Hood, not a type of Fume Hood, and takes the same position in the exhaust path. So does a Snorkel Exhaust - see Snorkel Exhaust with Its Own Exhaust Valve below.

4. The Exhaust VAV Control Valves across many zones often feed a common exhaust fan manifold which is shown as the Fan Group (HVAC). This equipment group consists of several Exhaust Fans that are staged and typically provide redundancy to the critical system.

5. There are many capabilities which are associated with the overall room. These are modeled as capabilities of the HVAC Pressurization Zone. A few of these are indicated in this example such as the Discharge Airflow Setpoint and Air Changes Per Hour but this is not an exhaustive list. Where the room controller totals the airflow in each direction, those totals are capabilities of the zone too: Zone Supply Air Flow Sensor, Total Exhaust Air Flow Sensor (general plus fume exhaust, without return) and Total Return Air Flow Sensor, each with its setpoint. The offset between the air supplied to the space and the air leaving it, sometimes labelled transferred air, is a Delta Air Flow Sensor and Delta Air Flow Setpoint on the zone, not a return point.

6. Similarly, each of the assets and asset groups shown in this example have capabilities associated with them. For simplicity on a few of these capabilities are shown such as the Face Velocity Setpoint on the Fume Hood or the Damper Position Actuator on the Supply VAV Airflow Control Valve.

### Snorkel Exhaust with Its Own Exhaust Valve

![HVACSnorkelExhaust-Example1](Images/HVACSnorkelExhaust-Example1.png)

1. A snorkel is a local exhaust capture point on a flexible arm over a bench or instrument. It is modeled as a Snorkel Exhaust, which is a type of Ventilation Hood and a sibling of the Fume Hood, not a type of Fume Hood: it has no sash, bypass or face velocity control. The Snorkel Exhaust isFedBy the HVAC Pressurization Zone of the room it draws air from, in the same way a Fume Hood is in the HVAC Pressurization Zone example above.

2. Where the snorkel has its own airflow valve, the Fume Exhaust VAV Airflow Control Valve isFedBy the Snorkel Exhaust. Use the Fume Exhaust valve, not the General Exhaust valve or the parent Exhaust VAV Airflow Control Valve, because the snorkel captures fumes at the source. Do not model the valve on its own with no Snorkel Exhaust: nothing would then say the valve serves a snorkel. The Fume Exhaust valve feeds the Exhaust Fan, or the Fan Group (HVAC) where the fans are manifolded as in the example above.

3. The airflow and damper points are capabilities of the valve, not of the snorkel. The Air Flow Sensor and the Damper Position Actuator are shown here; an Air Flow Setpoint, where the controller exposes one, belongs on the valve as well. The Snorkel Exhaust has no capabilities in this arrangement.

4. A snorkel's exhaust airflow is not modulated. Some snorkels are held at a constant airflow: that fixed flow is recorded on the Snorkel Exhaust as its Design Minimum Airflow and Design Maximum Airflow properties, set to the same value, as shown here. Others are switched on and off by the user, from a wall switch or a manual damper at the arm: for those, Design Minimum Airflow is 0 and Design Maximum Airflow is the design airflow.

5. The room's General Exhaust VAV Airflow Control Valve isFedBy the HVAC Pressurization Zone directly, with no hood between them, and feeds the same Exhaust Fan. The snorkel's airflow counts toward the room's exhaust alongside it, so the zone's supply and exhaust only balance when the snorkel is related to the zone.

### Exhaust Fan with a Bypass Damper

![HVACExhaustBypassDamper-Example1](Images/HVACExhaustBypassDamper-Example1.png)

1. Some laboratory exhaust fans serve a single point of capture, such as a ventilated table or a snorkel, and hold a constant duct static pressure. A Bypass Damper, sometimes called a bleed-in damper, modulates to draw room air into the duct as the flow through the point of capture changes. A snorkel is modeled as a Snorkel Exhaust. Only a snorkel tied directly into the exhaust fan, as shown here, has no exhaust valve. A snorkel with its own exhaust valve follows the Snorkel Exhaust with Its Own Exhaust Valve example above instead: the zone feeds the snorkel, which feeds a Fume Exhaust VAV Airflow Control Valve.

2. The isFedBy relationships indicate the direction of the airflow, as in the HVAC Pressurization Zone example. The Exhaust Fan isFedBy both the Bypass Damper and the Ventilation Hood.

3. The Bypass Damper isFedBy the HVAC Zone it draws air from, in the same way the HVAC Pressurization Zone feeds the Fume Hoods in the example above.

4. The Bypass Damper also has a locatedIn relationship to the Space where it is installed, which may be different from the space served by the HVAC Zone it draws air from.

5. The Damper Position Actuator and Damper Position State are capabilities of the Bypass Damper. The Exhaust Air Static Pressure Sensor and Exhaust Air Static Pressure Setpoint are capabilities of the Exhaust Fan.

## Dual Duct System

### Single Supply Fan AHU

![HVACDualDuctAHU-Example1](Images/HVACDualDuctAHU-Example1.png)

1. In this example, we show how to configure a Dual Duct Air Handling Unit which has a single Supply Fan with two Air Handling Discharge Sections - one for heated air (Hot Deck) and one for cooled air (Cold Deck).

2. The Supply Fan has its own capabilities such as the Fan Run Level Actuator and Fan VFD Frequency Sensor.

3. Each of the Hot and Cold Deck AHU Discharge Sections has their own capabilities such as a Discharge Air Temperature Sensor.

### Dual Supply Fan AHU

![HVACDualDuctAHU-Example2](Images/HVACDualDuctAHU-Example2.png)

1. In this example, we show how to configure a Dual Duct Air Handling Unit which has a separate supply fan for each deck. The Hot and Cold Deck AHU Discharge Sections each have an isPartOf relationship to the AHU, as in the single fan example above.

2. Each deck's fan is a component of its discharge section rather than of the AHU. The Hot Deck fan is a Supply Fan with an isPartOf relationship to the Hot Deck AHU Discharge Section, and carries its own capabilities such as the Fan Run Level Actuator and Fan VFD Frequency Sensor. The fan uses the plain Supply Fan model: the deck it serves is given by the section it is part of, so the Hot Deck Supply Fan and Cold Deck Supply Fan models are not used.

3. Where a deck has more than one fan, the fans are modeled as a Supply Fan Group with an isPartOf relationship to that deck's discharge section, following AHU Fan Arrays below. Here the Cold Deck has two fans, and the Supply Fan Group holds their common Fan Run Level Actuator and Fan VFD Frequency Sensor.

4. Each Supply Fan in the array is includedIn the Supply Fan Group and carries its own Fan Run State.

5. A Dual Duct AHU with a single Supply Fan serving both decks keeps that fan on the AHU, as in the single fan example above. The fan belongs to a section only when it serves that section alone.

### Dual Duct VAV Box

![HVACDualDuctVAV-Example1](Images/HVACDualDuctVAV-Example1.png)

1. In this example, we show how to configure a Dual Duct VAV Box which has a Hot Deck Inlet Damper and Cold Deck Inlet Damper.

2. Each Damper has their own capabilities such as the Damper Position Actuator.

3. Just like single duct systems, there is an isFedBy relationship from the VAV Box to the Air Handling Unit

## AHU Fan Arrays

### Single Fan Group

![HVACAHUFanArray-Example1](Images/HVACAHUFanArray-Example1.png)

1. In this example, we show how to configure an Air Handling Unit which has multiple fans in the same section. This may be two fans as indicated here or a fan array with more individual fans. The Supply Fan Group has an isPartof relationship to the parent AHU.

2. Each Supply Fan is includedIn the Supply Fan Group. Note that the includedIn relationship is used because Fan Groups are asset collections and the Asset->Collection relationship uses includedIn rather than isPartOf.

3. Each Supply Fan has their own capabilities such as their Fan Run State.

4. Often the fans in the group will have common control points such as a single run level command. Here we show that the Supply Fan Group has a Fan Run Level Actuator and a Fan VFD Frequency Sensor.

### Independently Enabled Fan Groups

![HVACAHUFanArray-Example2](Images/HVACAHUFanArray-Example2.png)

1. Some large fan arrays are divided into subsets of fans which can be enabled independently of each other, while the array as a whole is still driven by a single master enable and a single master speed command. Those master points command the entire array rather than any one fan or subset, so they are capabilities of the Air Handling Unit itself and use the Discharge Fan models - here a Discharge Fan Run Actuator and a Discharge Fan Run Level Actuator. The Discharge designation is what distinguishes them from the return, relief and exhaust fan commands which may also be capabilities of the same AHU.

2. Each independently enabled subset of the array is modeled as its own Supply Fan Group, and each Supply Fan Group has an isPartOf relationship to the AHU. In this example the first three fans can be enabled separately from the last three, so two Supply Fan Groups are shown. The presence of more than one Supply Fan Group is what makes the master points on the AHU necessary - with a single group, that group would carry the enable and speed points itself.

3. The run and speed points which belong to a subset are capabilities of that Supply Fan Group and use the plain Fan models - Fan Run State, Fan VFD Frequency Sensor and Fan Run Level Actuator. The Discharge designation is not used here, because these points belong to a component rather than to the AHU.

4. Each Supply Fan is includedIn its Supply Fan Group, in the same way as the single fan group example above.

5. Each individual Supply Fan carries its own Fan Run State.

### Where Fan Run and Speed Points Belong

Both examples above follow the same rule for the placement of fan run and speed points. The rule matters because it is what allows a rules engine to resolve whether an air handling unit is running.

1. Plain fan run and speed points belong on a fan, never on the AHU. Fan Run State, Fan Run Actuator, Fan Run Level Actuator, Fan Run Level State and Fan VFD Frequency Sensor should be a capability of a fan such as a Supply Fan, or of a fan group such as a Supply Fan Group. They should not be a direct capability of the Air Handling Unit.

2. Where the whole array is enabled together, which is the common case, use a single fan group. Model one Supply Fan Group holding the run and speed points for the array, with every fan includedIn that group, as in the first example. The plain Fan models are used on the group and the Discharge designation is neither needed nor wanted.

3. The Discharge Fan models are the narrow exception. Discharge Fan Run State, Discharge Fan Run Actuator, Discharge Fan Run Level Actuator and Discharge Fan Run Level State are the only fan run models which belong as direct capabilities of an AHU, and only in the case shown in the second example - a fan array whose subsets are enabled independently of each other, with a single master enable or speed command for the whole array. Those master points have no single fan or fan group to belong to, which is why they sit on the AHU. In practice the test is whether the AHU has more than one Supply Fan Group. If it has only one, that group can hold the array-wide enable and speed points itself, using the plain Fan models, and the Discharge Fan models are neither needed nor correct.

4. A Discharge Fan point attached to a fan or a fan group is incorrect. If a run or speed point is a capability of a component, it should use the plain Fan model. A Discharge Fan Run State attached to a Supply Fan, for example, should be a Fan Run State.

A plain fan point attached directly to the AHU is not merely unconventional, it is inert. A rules engine resolving the run status of an air handling unit looks first for a Discharge Fan Run State on the AHU, then for run points on the AHU's fan groups, then on the fans within those groups, and finally on fans attached directly to the AHU. No step in that sequence reads a plain Fan Run State from the AHU twin itself, so a point parented to the AHU by mistake binds to nothing and contributes nothing to whether the unit is considered enabled.

### Fan Isolation Dampers

In a fan array, each fan often has its own damper which closes when that fan is off, so that air from the running fans does not flow backwards through the idle one. These dampers are modeled as follows.

1. Each fan's damper is an Isolation Damper with an isPartOf relationship to the Supply Fan it sits on. It is a component of that fan, not of the Supply Fan Group or the Air Handling Unit. This adds a level of nesting (AHU, then Supply Fan Group, then Supply Fan, then Isolation Damper), and that is intended: the damper belongs to one fan and opens and closes with it.

2. Use the Isolation Damper model rather than Smoke Damper. These dampers isolate an idle fan rather than stop the spread of smoke. Smoke Damper extends Isolation Damper and should be kept for dampers whose purpose is smoke control, such as the Supply, Return, Outside Air and Exhaust Smoke Dampers on the AHU itself.

3. Each Isolation Damper carries its own capabilities, typically a Damper Open State and Damper Open Actuator, or a Damper Closed State where only a closed end switch is available. A modulating damper uses the Damper Position Actuator and Damper Position State instead.

4. The same pattern applies to fans in a Return Fan Group or Exhaust Fan Group, and to a single fan with its own isolation damper.

## Chilled Beam

Chilled Beams are a type of terminal unit located in a ceiling that receive chilled water to cool a space. Passive chilled beams use natural convection to provide conditioning to the space whereas active chilled beams have a primary air supply which forces the air into the space. Active chilled beams may also receive hot water to enable heating a space.

### Active Chilled Beam

![HVACChilledBeam-Example1](Images/HVACChilledBeam-Example1.png)

1. Each Active Chilled Beam is fed by Supply Air from an upstream unit. In this example, we show that being a Constant Air Volume Box (CAV Box).

2. Each chilled beam has a Cooling Coil component (Cooling Coil isPartOf Active Chilled Beam) and a Chilled Water Valve which controls flow to that coil (Cooling Coil isFedBy Chilled Water Valve), following the coil and valve pattern in Asset Components. The valve relates to the beam only through its coil, and chilled water reaches the beam through the valve: the valves are fed by the chilled water plant (Chilled Water Valve isFedBy Chilled Water Pump).

3. Points that are associated with the primary supply air control, such as the Discharge Air Temperature Sensor and the Discharge Airflow Sensor, are associated with the upstream unit which is controlling the airflow such as the CAV Box. Zone air points are not: they belong to the HVAC Zone, as the next example shows.

4. The valve position command and feedback points, such as the Valve Position Actuator, are capabilities of the valve twin. They are never capabilities of the chilled beam itself.

### Active Chilled Beam and the HVAC Zone

![HVACChilledBeam-Example2](Images/HVACChilledBeam-Example2.png)

1. An Active Chilled Beam is the last device in the supply air path, so it is the unit which feeds the HVAC Zone. The HVAC Zone isFedBy each Active Chilled Beam which serves it. Several beams per zone is common, and each has its own isFedBy relationship from the zone. Where the beams are commissioned as a set, they may also be includedIn a Chilled Beam Group, and the HVAC Zone may be fed by the group rather than by each beam.

2. Each Active Chilled Beam isFedBy the CAV Box or VAV Box which supplies its primary air. The box does not feed the HVAC Zone directly, in the same way that an Air Handling Unit upstream of a VAV Box does not feed the zone directly.

3. The HVAC Zone carries one Zone Air Temperature Sensor and one of each Zone Air Temperature Setpoint, regardless of how many beams serve it, following Where Zone Air Points Belong above. The beams carry no zone air points, however the beam controllers are configured: whether one beam controller runs the zone loop, the box runs it, or each beam modulates its valve against the shared zone sensor, the zone points are the same and sit on the zone. Each beam's Cooling Coil and Chilled Water Valve components are modeled as in the Active Chilled Beam example above, with the valve points on the valve.

4. A VAV Box or CAV Box which only feeds Active Chilled Beams has no relationship to the HVAC Zone. Its zone is reached through the beams it feeds. Do not add a second isFedBy from the HVAC Zone to the box to shortcut this: a zone fed by both the box and the beams it supplies double-counts every unit on that zone.

### Passive Chilled Beam and the HVAC Zone

![HVACChilledBeam-Example3](Images/HVACChilledBeam-Example3.png)

1. A Passive Chilled Beam has no primary air supply, so it is not in the supply air path at all. It conditions the zone directly by convection from its Cooling Coil, which is fed by Chilled Water only through the beam's Chilled Water Valve (Cooling Coil isPartOf Passive Chilled Beam, Cooling Coil isFedBy Chilled Water Valve, Chilled Water Valve isFedBy Chilled Water Pump).

2. The HVAC Zone therefore has two feeders: it isFedBy the Passive Chilled Beam and isFedBy the VAV Box or CAV Box which ventilates the zone (substance SupplyAir). The zone-to-beam relationship carries no substance, because an HVAC Zone's isFedBy substance is an air substance and the beam delivers conditioning by convection rather than by feeding the zone a substance. Both relationships are correct, and the zone having two feeders is the expected shape for this system.

3. The zone air points are capabilities of the HVAC Zone. The VAV Box carries its own discharge air points; the Passive Chilled Beam carries no points of its own, and its valve position points are capabilities of the Chilled Water Valve.

## Duct Heater

A Duct Heater is a heating section installed in the supply ductwork, outside the casing of the unit which supplies its air. It is electric (Electric Duct Heater), hot water (Hot Water Duct Heater) or steam (Steam Duct Heater). Most often it is the reheat for a single VAV Box or CAV Box; on some single-zone systems it is the heating stage downstream of an Air Handling Unit, controlled by the unit's sequence but mounted in the duct. In both cases the heater sits in the supply air path between the upstream unit and the HVAC Zone, so it is modeled as the last device in that path, in the same way as an Active Chilled Beam.

### Duct Heater Downstream of a Terminal Unit

![HVACDuctHeater-Example1](Images/HVACDuctHeater-Example1.png)

1. The Duct Heater is the last device in the supply air path, so it is the unit which feeds the HVAC Zone. The HVAC Zone isFedBy the Duct Heater (substance SupplyAir).

2. The Duct Heater isFedBy the VAV Box or CAV Box which supplies its air, and the box isFedBy the Air Handling Unit as usual. The full path is HVAC Zone isFedBy Duct Heater isFedBy VAV Box isFedBy Air Handling Unit.

3. The Duct Heater has a Heating Coil component (Heating Coil isPartOf Duct Heater). For a hot water or steam heater, the valve which controls flow to the coil feeds the coil (Heating Coil isFedBy the valve), and the valve position points are capabilities of the valve, following the coil and valve pattern in Asset Components. Points which describe the heater itself, such as its Discharge Air Temperature Sensor and its High Temperature Alarm State (the high-limit cutout), are capabilities of the Duct Heater.

4. The zone air points are capabilities of the HVAC Zone, following Where Zone Air Points Belong above. Neither the heater nor the box carries them, even where the box controller runs the zone loop and commands the heater.

5. The VAV Box keeps its own airflow and damper points, but has no relationship to the HVAC Zone. Its zone is reached through the heater it feeds. Do not add a second isFedBy from the HVAC Zone to the box to shortcut this: a zone fed by both the box and the heater the box supplies double-counts the box on that zone.

### Duct Heater with No Terminal Unit

![HVACDuctHeater-Example2](Images/HVACDuctHeater-Example2.png)

1. Where there is no terminal unit in the path, for example a single-zone Air Handling Unit with a duct-mounted heating stage downstream of its supply fan, the Duct Heater isFedBy the Air Handling Unit (or the AHU group which supplies it) directly.

2. The HVAC Zone isFedBy the Duct Heater. The full path is HVAC Zone isFedBy Duct Heater isFedBy Air Handling Unit.

3. The zone air points are capabilities of the HVAC Zone. The Air Handling Unit keeps its own discharge air temperature, measured upstream of the heater; the Duct Heater carries the discharge air temperature measured downstream of it, which is the air delivered to the zone.

4. The Air Handling Unit has no relationship to the HVAC Zone, and the HVAC Zone has no isFedBy to the Air Handling Unit. Its zone is reached through the heater, as in the example above.

5. Where the heater is built into the Air Handling Unit's casing rather than mounted in the duct, it is not a Duct Heater: model it as a Heating Coil component of the Air Handling Unit, and relate the HVAC Zone to the Air Handling Unit directly.
