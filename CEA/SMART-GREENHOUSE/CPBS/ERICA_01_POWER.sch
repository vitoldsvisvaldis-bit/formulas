EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 2 10
Title "POWER — 24V / 12V / 5V / 3V3"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
POWER TREE: 24V FIELD -> 12V -> 5V -> 3V3
$Comp
L ERICA:POWER J1
U 1 1 84B73958
P 1800 2500
F 0 "J1" H 1900 2600 50  0000 C CNN
F 1 "24V FIELD INPUT" H 1900 2400 50  0000 C CNN
F 2 "" H 1800 2500 50  0001 C CNN
F 3 "" H 1800 2500 50  0001 C CNN
	1    1800 2500
	1    0    0    -1
$EndComp
$Comp
L ERICA:FUSE F1
U 1 1 1738A80F
P 3400 2500
F 0 "F1" H 3500 2600 50  0000 C CNN
F 1 "24V PROTECTION" H 3500 2400 50  0000 C CNN
F 2 "" H 3400 2500 50  0001 C CNN
F 3 "" H 3400 2500 50  0001 C CNN
	1    3400 2500
	1    0    0    -1
$EndComp
$Comp
L ERICA:TVS D1
U 1 1 71013EE5
P 4700 2500
F 0 "D1" H 4800 2600 50  0000 C CNN
F 1 "24V TVS" H 4800 2400 50  0000 C CNN
F 2 "" H 4700 2500 50  0001 C CNN
F 3 "" H 4700 2500 50  0001 C CNN
	1    4700 2500
	1    0    0    -1
$EndComp
$Comp
L ERICA:REG U1
U 1 1 E308211E
P 6500 2500
F 0 "U1" H 6600 2600 50  0000 C CNN
F 1 "24V -> 12V" H 6600 2400 50  0000 C CNN
F 2 "" H 6500 2500 50  0001 C CNN
F 3 "" H 6500 2500 50  0001 C CNN
	1    6500 2500
	1    0    0    -1
$EndComp
$Comp
L ERICA:REG U2
U 1 1 ADCAF937
P 8500 2500
F 0 "U2" H 8600 2600 50  0000 C CNN
F 1 "12V -> 5V" H 8600 2400 50  0000 C CNN
F 2 "" H 8500 2500 50  0001 C CNN
F 3 "" H 8500 2500 50  0001 C CNN
	1    8500 2500
	1    0    0    -1
$EndComp
$Comp
L ERICA:REG U3
U 1 1 BBE7C4F0
P 10500 2500
F 0 "U3" H 10600 2600 50  0000 C CNN
F 1 "5V -> 3V3" H 10600 2400 50  0000 C CNN
F 2 "" H 10500 2500 50  0001 C CNN
F 3 "" H 10500 2500 50  0001 C CNN
	1    10500 2500
	1    0    0    -1
$EndComp
Wire Wire Line
	2450 2500 3250 2500
Wire Wire Line
	4050 2500 4550 2500
Wire Wire Line
	5200 2500 6350 2500
Wire Wire Line
	7200 2500 8350 2500
Wire Wire Line
	9200 2500 10350 2500
Text Label 2700 2500 0    50   ~ 0
+24V_FIELD
Text Label 5600 2500 0    50   ~ 0
+24V_PROTECTED
Text Label 7600 2500 0    50   ~ 0
+12V
Text Label 9600 2500 0    50   ~ 0
+5V
Text Label 11100 2500 0    50   ~ 0
+3V3
Wire Wire Line
	2300 4700 4200 4700
Text HLabel 1100 4700 0    50   Input ~ 0
VIN_24V
Text Label 2400 4700 0    50   ~ 0
VIN_24V
Wire Wire Line
	2300 5000 4200 5000
Text HLabel 1100 5000 0    50   Output ~ 0
+12V
Text Label 2400 5000 0    50   ~ 0
+12V
Wire Wire Line
	2300 5300 4200 5300
Text HLabel 1100 5300 0    50   Output ~ 0
+5V
Text Label 2400 5300 0    50   ~ 0
+5V
Wire Wire Line
	2300 5600 4200 5600
Text HLabel 1100 5600 0    50   Output ~ 0
+3V3
Text Label 2400 5600 0    50   ~ 0
+3V3
Wire Wire Line
	2300 5900 4200 5900
Text HLabel 1100 5900 0    50   BiDi ~ 0
GND
Text Label 2400 5900 0    50   ~ 0
GND
Text Notes 700 7300 0    65   ~ 0
230VAC intentionally outside this PCB. The board starts at isolated 24VDC.
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
