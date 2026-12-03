# Digital Twin Samples - Assets

Assets are one of the most prevalent entities and thus a fundamental concept to model with a digital twin. Many other models form relationships with assets such as defining an asset’s location or a space it serves; assigning an asset’s capabilities such as sensors, actuators or states; and grouping assets into equipment groups and systems.

An Asset is defined as a physical object which generally has a manufacturer, model number, and serial number. There are three primary types of assets from which all others derive from: Architectural, Equipment, and Furniture.

## Asset Locations

![AssetLocation-Example1](Images/AssetLocation-Example1.png)

1. In this example, the Air Handling Unit is locatedIn a Room. A Room is the most atomic type of space within a Building. It is the best type of Space to define an asset’s location because it the most specific and all parent spaces such as Level and Building can be inferred through a query. This is typically achieved when an Asset twin is sourced from a BIM file.

2. When a Room is unknown, the next best option is to locate an Asset on a Level. This will enable the Asset to be searchable from a floor-specific user interface in the WillowTwin.

3. When a Level is unknown, the last option is locating as Asset in a Building. This may be the case when the Air Handling Unit is discovered by connecting to a BMS and no spatial context is known. By attaching the asset to the Building, Level, or Room, it enables the Air Handling Unit to be queried and searched within the Building.

4. Not all assets may be physically located within a Building. In this example, the Generator is located on the premises outside the Building, so it is locatedIn the Land which the Building sits on.

## Asset Groups

Asset Groups are a means of giving identity to a collection of common assets which are performing a joint operational task or being managed as a single entity. This concept is both powerful and flexible in how to more accurately describe the real world where traditional relational database schemas fall short.

![AssetGroups-Example1](Images/AssetGroups-Example1.png)

 1. The Pump Group is a collection of two pumps which are working together and have a shared controller (not shown). This is a very common scenario where pumps are operating in parallel with common piping or pumps are deployed with redundancy such that only a single pump is required to carry the process load.

2. Because Asset Groups are Collections, the Pump assets use the includedIn relationship in this example.

3. Similar to the Pump Group, this example shows a Cooling Tower Group and Heat Exchanger Group. Asset and Equipment groups are defined by their underlying asset type. If there is a desire to group assets of different types, this should be considered a System.

4. Just as Assets can feed other Assets using the isFedBy relationship, so too can Asset Groups. In this example, the Cooling Tower Group is feeding Condenser Water to the Pump Group. This is very common when a common pipe feeds multiple assets in parallel. The isFedBy relationship can be thought of as the physical piping. Just as twins can have Properties, so too can relationships. In this example, the isFedBy relationship defines the substance Condenser Water which is being fed. The full list of substances can be found on the REC Equipment definition. It is recommended to be as specific as possible when defining the substance such as using Condenser Water instead of Water.

## Systems

Systems are another means of giving identity to a collection of assets which are performing a joint operational task or being managed as a single entity. Systems can be comprised of many different types of assets whereas Asset Groups are a collection of the same type of asset. Common Systems in a building include HVAC Chilled Water System, HVAC Supply Air System, Plumbing Domestic Water System, Fire Protection Sprinkler System, AC Electrical System, and ICT Ethernet Network System.

![System-Example1](Images/System-Example1.png)

 1. The Domestic Hot Water Recirculation System is a plumbing system which includes several equipment types for the purpose of circulating hot water to various plumbing fixtures such as Faucets to make hot water readily available. In this example, the Domestic Hot Water System collection includes 5 assets and a loop of water as described below. Because most water distribution systems includes loops of water with widely varying configurations, the graph database is easily able to depict the loops with flexible relationships whereas a relational database would be challenged due to its rigid structure.

2. Hot Water is generated in the Electric Tank Water Heater, so it is generally considered the starting point for a domestic hot water distribution system. The water heater itself is connected to several systems including an incoming Cold Domestic Water feed and an AC Electrical system to power the heating element.

3. The water heater feeds water to a Plumbing Valve which can be used to shut-off or isolate water downstream in case maintenance needs to be performed on the Faucet. In normal operations, the valve is open and sends water to the Faucet.

4. The Plumbing Valve #3 also sends the water to the Domestic Water Pump which is performing the work of circulating the water back to the water heater via another Plumbing Valve.

## Asset Components

Asset components are parts of an asset that have their own identity. This is a flexible way to model assets that can have a variety of configurations and quantities of types of components.

### Air Handling Units

![AssetComponent-Example1](Images/AssetComponents-Example1.png)

1. The `isPartOf` relationship is used between two assets to define the Asset-Component hierarchy. In this example, there is a Supply Fan and Exhaust Fan that are part of (components of) the Air Handling Unit. The ontology does not put any constraints on which types of assets can be components of an asset. In other words, the defintion of "asset component" is defined purely by the isPartOf relationship.

2. When capabilities are associated with a component, they are directly related to the component twin.

3. When there are hydronic coils that are components of an equipment, they will often have an associated valve to control flow to the coil. The position command and feedback points for the valve will typically be hosted on the same controller as the equipment. Regardless of the actual real-world location of the valve, in this scenario we use the `isFedBy` relationship, rather than an `isPartOf`, to indicate that the valve feeds the coil.

### Coil and Valve Points

The points which say how hard a coil is working are capabilities of the coil, or of the valve which feeds it. They are never capabilities of the equipment the coil is part of, whether that is an Air Handling Unit, Fan Coil Unit, VAV Box, Chilled Beam or Duct Heater.

1. For a hydronic coil (chilled water, hot water or steam), a coil output which is a hardware analog output wired to the valve actuator is the valve's command. It is a Valve Position Actuator on the valve which feeds the coil. Valve position feedback is a Valve Position State on the same valve, and a two-position valve uses the Valve Open Actuator and Valve Open State.

2. A coil output which is a software value in the controller, for example a heating or cooling signal which the controller passes on to the valve or heater, is the coil's level. It is a Cooling Level Actuator or Heating Level Actuator on the coil, using the Reheat or Preheat model where the coil is a Reheat Coil or Preheat Coil. Level feedback, such as the Reheat Level State on a Reheat Coil, is a capability of the coil in the same way.

3. Electric, DX and gas coils have no valve. A modulating output is a Level Actuator or Level State on the coil, and a staged output is a Stage Actuator on the coil, with its stage number in `categorizationProperties.stage`.

4. A signal is modeled once. A point which is the valve's command is not also modeled as the coil's level. A coil carries at most one of each level point, and a valve at most one of each position point.

5. A level point is only modeled where the coil component is modeled. Terminal units without a coil, such as a cooling-only VAV Box or a dual duct box, often publish a cooling or heating percentage. That value is the controller's control loop output, which resets the airflow setpoint or positions a damper, and is not the level of any coil. It is not modeled as a Cooling Level or Heating Level point on the unit.

### Heat Exchangers

![AssetComponent-Example1](Images/AssetComponents-Example2.png)

1. Heat Exchangers and Transformers have Primary and Secondary Sides as shown in this image. While these aren't often considered servicable components like other assets, we define them using the same `isPartOf` relationship.
2. This allows the corresponding capabilities for the 4 connection points of entering/leaving to be defined as shown in the diagram for EnteringWaterTemperatureSensor and LeavingWaterTemperatureSensor for each side.
3. Energy Recovery Devices follow the same pattern, but because both of their streams are air rather than water, the two sides are named for the airstreams they carry: an `EnergyRecoveryDeviceSupplySide` and an `EnergyRecoveryDeviceExhaustSide`, each related to the device with `isPartOf`. The entering/leaving capabilities for each side are hosted on the side twin in the same way.

![AssetComponent-Example3](Images/AssetComponents-Example3.png)

1. The Primary and Secondary Sides are part of the Heat Exchanger, as described above.
2. When a heat exchanger side has a control valve, the valve feeds the side, so we use the `isFedBy` relationship (Heat Exchanger Primary Side isFedBy Heating Hot Water Valve) rather than an `isPartOf`. This mirrors the coil and valve pattern shown for Air Handling Units. The valve is never modeled as part of the side. Steam valves such as the `OneThirdSteamValve` and `TwoThirdsSteamValve` follow the same pattern, with each valve feeding the side, as do the chilled water equivalents `OneThirdChilledWaterValve` and `TwoThirdsChilledWaterValve`.
3. The valve position command and feedback points, such as the ValvePositionActuator and ValvePositionState, are capabilities of the valve twin.
4. The entering/leaving temperature sensors remain capabilities of the side twin, so the side carries the thermal performance and the valve carries the control.
5. The same pattern applies to an HVAC Heat Exchanger Group. The `HeatExchangerGroupPrimarySide` and `HeatExchangerGroupSecondarySide` are part of the group, and a control valve feeding the group side is modeled as Heat Exchanger Group Primary Side isFedBy Valve.