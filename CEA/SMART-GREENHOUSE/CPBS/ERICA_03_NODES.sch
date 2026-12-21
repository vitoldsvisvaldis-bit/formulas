EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 4 10
Title "DISTRIBUTED MCU NODES / LOCAL I2C"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
LOCAL MCU NODE FABRIC — one motherboard, multiple independent deterministic nodes
$Comp
L ERICA:ATmega328P U1
U 1 1 03C64AB7
P 2800 2500
F 0 "U1" H 2900 2600 50  0000 C CNN
F 1 "ENV01 / ENVIRONMENT" H 2900 2400 50  0000 C CNN
F 2 "" H 2800 2500 50  0001 C CNN
F 3 "" H 2800 2500 50  0001 C CNN
	1    2800 2500
	1    0    0    -1
$EndComp
Text Notes 2100 3200 0    55   ~ 0
I2C address: 0x10   |   watchdog: required
$Comp
L ERICA:ATmega328P U2
U 1 1 BE76573A
P 5600 2500
F 0 "U2" H 5700 2600 50  0000 C CNN
F 1 "WATER01 / WATER / CHEMISTRY" H 5700 2400 50  0000 C CNN
F 2 "" H 5600 2500 50  0001 C CNN
F 3 "" H 5600 2500 50  0001 C CNN
	1    5600 2500
	1    0    0    -1
$EndComp
Text Notes 4900 3200 0    55   ~ 0
I2C address: 0x11   |   watchdog: required
$Comp
L ERICA:ATmega328P U3
U 1 1 EDA728EC
P 8400 2500
F 0 "U3" H 8500 2600 50  0000 C CNN
F 1 "IO01 / DIGITAL I/O" H 8500 2400 50  0000 C CNN
F 2 "" H 8400 2500 50  0001 C CNN
F 3 "" H 8400 2500 50  0001 C CNN
	1    8400 2500
	1    0    0    -1
$EndComp
Text Notes 7700 3200 0    55   ~ 0
I2C address: 0x12   |   watchdog: required
$Comp
L ERICA:ATmega328P U4
U 1 1 BFF13C9A
P 11200 2500
F 0 "U4" H 11300 2600 50  0000 C CNN
F 1 "ACT01 / ACTUATORS" H 11300 2400 50  0000 C CNN
F 2 "" H 11200 2500 50  0001 C CNN
F 3 "" H 11200 2500 50  0001 C CNN
	1    11200 2500
	1    0    0    -1
$EndComp
Text Notes 10500 3200 0    55   ~ 0
I2C address: 0x13   |   watchdog: required
$Comp
L ERICA:ATmega328P U5
U 1 1 7C6E2A3F
P 4200 5300
F 0 "U5" H 4300 5400 50  0000 C CNN
F 1 "LIGHT01 / LIGHTING" H 4300 5200 50  0000 C CNN
F 2 "" H 4200 5300 50  0001 C CNN
F 3 "" H 4200 5300 50  0001 C CNN
	1    4200 5300
	1    0    0    -1
$EndComp
Text Notes 3500 6000 0    55   ~ 0
I2C address: 0x14   |   watchdog: required
Wire Wire Line
	1900 7800 14200 7800
Text HLabel 1050 7800 0    50   Input ~ 0
+5V
Text Label 2100 7800 0    50   ~ 0
+5V
Wire Wire Line
	1900 8080 14200 8080
Text HLabel 1050 8080 0    50   Input ~ 0
+3V3
Text Label 2100 8080 0    50   ~ 0
+3V3
Wire Wire Line
	1900 8360 14200 8360
Text HLabel 1050 8360 0    50   BiDi ~ 0
GND
Text Label 2100 8360 0    50   ~ 0
GND
Wire Wire Line
	1900 8640 14200 8640
Text HLabel 1050 8640 0    50   BiDi ~ 0
I2C_SDA
Text Label 2100 8640 0    50   ~ 0
I2C_SDA
Wire Wire Line
	1900 8920 14200 8920
Text HLabel 1050 8920 0    50   BiDi ~ 0
I2C_SCL
Text Label 2100 8920 0    50   ~ 0
I2C_SCL
Wire Wire Line
	1900 9200 14200 9200
Text HLabel 1050 9200 0    50   BiDi ~ 0
NODE_INT
Text Label 2100 9200 0    50   ~ 0
NODE_INT
Text Notes 700 10500 0    55   ~ 0
Exact MCU package/pin assignment is frozen only after electrical resource allocation; legacy firmware pins are evidence, not authority.
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
