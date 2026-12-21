EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 7 10
Title "ACTUATORS / PUMP / VALVES / RELAYS"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
ACTUATOR DOMAIN — pumps / valves / relays / thyristor driver interfaces
$Comp
L ERICA:ATmega328P U1
U 1 1 EFCA94A3
P 3300 2800
F 0 "U1" H 3400 2900 50  0000 C CNN
F 1 "ACT01" H 3400 2700 50  0000 C CNN
F 2 "" H 3300 2800 50  0001 C CNN
F 3 "" H 3300 2800 50  0001 C CNN
	1    3300 2800
	1    0    0    -1
$EndComp
$Comp
L ERICA:DRIVER Q1
U 1 1 27CB99BB
P 6500 2100
F 0 "Q1" H 6600 2200 50  0000 C CNN
F 1 "PUMP DRIVER #1" H 6600 2000 50  0000 C CNN
F 2 "" H 6500 2100 50  0001 C CNN
F 3 "" H 6500 2100 50  0001 C CNN
	1    6500 2100
	1    0    0    -1
$EndComp
$Comp
L ERICA:DRIVER Q2
U 1 1 4A5D0DC2
P 6500 3200
F 0 "Q2" H 6600 3300 50  0000 C CNN
F 1 "PUMP DRIVER #2" H 6600 3100 50  0000 C CNN
F 2 "" H 6500 3200 50  0001 C CNN
F 3 "" H 6500 3200 50  0001 C CNN
	1    6500 3200
	1    0    0    -1
$EndComp
$Comp
L ERICA:GPIO U2
U 1 1 13E10115
P 9300 2500
F 0 "U2" H 9400 2600 50  0000 C CNN
F 1 "VALVE BANK" H 9400 2400 50  0000 C CNN
F 2 "" H 9300 2500 50  0001 C CNN
F 3 "" H 9300 2500 50  0001 C CNN
	1    9300 2500
	1    0    0    -1
$EndComp
$Comp
L ERICA:GPIO U3
U 1 1 8644C365
P 9300 4300
F 0 "U3" H 9400 4400 50  0000 C CNN
F 1 "RELAY BANK" H 9400 4200 50  0000 C CNN
F 2 "" H 9300 4300 50  0001 C CNN
F 3 "" H 9300 4300 50  0001 C CNN
	1    9300 4300
	1    0    0    -1
$EndComp
$Comp
L ERICA:DRIVER Q3
U 1 1 B628DBDB
P 12300 3400
F 0 "Q3" H 12400 3500 50  0000 C CNN
F 1 "THYRISTOR / SSR" H 12400 3300 50  0000 C CNN
F 2 "" H 12300 3400 50  0001 C CNN
F 3 "" H 12300 3400 50  0001 C CNN
	1    12300 3400
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 6800 14500 6800
Text HLabel 1050 6800 0    50   Input ~ 0
PUMP_PWM_01
Text Label 2100 6800 0    50   ~ 0
PUMP_PWM_01
Wire Wire Line
	1900 7100 14500 7100
Text HLabel 1050 7100 0    50   Input ~ 0
PUMP_PWM_02
Text Label 2100 7100 0    50   ~ 0
PUMP_PWM_02
Wire Wire Line
	1900 7400 14500 7400
Text HLabel 1050 7400 0    50   Input ~ 0
VALVE_01
Text Label 2100 7400 0    50   ~ 0
VALVE_01
Wire Wire Line
	1900 7700 14500 7700
Text HLabel 1050 7700 0    50   Input ~ 0
VALVE_02
Text Label 2100 7700 0    50   ~ 0
VALVE_02
Wire Wire Line
	1900 8000 14500 8000
Text HLabel 1050 8000 0    50   Input ~ 0
VALVE_03
Text Label 2100 8000 0    50   ~ 0
VALVE_03
Wire Wire Line
	1900 8300 14500 8300
Text HLabel 1050 8300 0    50   Input ~ 0
VALVE_04
Text Label 2100 8300 0    50   ~ 0
VALVE_04
Wire Wire Line
	1900 8600 14500 8600
Text HLabel 1050 8600 0    50   Input ~ 0
RELAY_01
Text Label 2100 8600 0    50   ~ 0
RELAY_01
Wire Wire Line
	1900 8900 14500 8900
Text HLabel 1050 8900 0    50   Input ~ 0
RELAY_02
Text Label 2100 8900 0    50   ~ 0
RELAY_02
Wire Wire Line
	1900 9200 14500 9200
Text HLabel 1050 9200 0    50   Input ~ 0
THYRISTOR_PWM
Text Label 2100 9200 0    50   ~ 0
THYRISTOR_PWM
Text Notes 700 10300 0    58   ~ 0
Driver stage must be dimensioned for field current/voltage and transients; flyback/snubber/isolation as applicable.
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
