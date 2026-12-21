EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 10 10
Title "DEBUG / PROGRAMMING / TEST POINTS"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
SERVICE — UPDI / DEBUG / I2C / TEST POINTS
$Comp
L ERICA:HEADER J1
U 1 1 DF6C078F
P 2700 2300
F 0 "J1" H 2800 2400 50  0000 C CNN
F 1 "UPDI 1x3" H 2800 2200 50  0000 C CNN
F 2 "" H 2700 2300 50  0001 C CNN
F 3 "" H 2700 2300 50  0001 C CNN
	1    2700 2300
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J2
U 1 1 65F2E890
P 5600 2300
F 0 "J2" H 5700 2400 50  0000 C CNN
F 1 "UART DEBUG" H 5700 2200 50  0000 C CNN
F 2 "" H 5600 2300 50  0001 C CNN
F 3 "" H 5600 2300 50  0001 C CNN
	1    5600 2300
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J3
U 1 1 1D639FF7
P 8500 2300
F 0 "J3" H 8600 2400 50  0000 C CNN
F 1 "I2C SERVICE" H 8600 2200 50  0000 C CNN
F 2 "" H 8500 2300 50  0001 C CNN
F 3 "" H 8500 2300 50  0001 C CNN
	1    8500 2300
	1    0    0    -1
$EndComp
$Comp
L ERICA:TEST TP1
U 1 1 9FE6785B
P 11200 2000
F 0 "TP1" H 11300 2100 50  0000 C CNN
F 1 "+24V TP" H 11300 1900 50  0000 C CNN
F 2 "" H 11200 2000 50  0001 C CNN
F 3 "" H 11200 2000 50  0001 C CNN
	1    11200 2000
	1    0    0    -1
$EndComp
$Comp
L ERICA:TEST TP2
U 1 1 08613B2C
P 11200 2800
F 0 "TP2" H 11300 2900 50  0000 C CNN
F 1 "+5V TP" H 11300 2700 50  0000 C CNN
F 2 "" H 11200 2800 50  0001 C CNN
F 3 "" H 11200 2800 50  0001 C CNN
	1    11200 2800
	1    0    0    -1
$EndComp
$Comp
L ERICA:TEST TP3
U 1 1 EAFC7923
P 11200 3600
F 0 "TP3" H 11300 3700 50  0000 C CNN
F 1 "+3V3 TP" H 11300 3500 50  0000 C CNN
F 2 "" H 11200 3600 50  0001 C CNN
F 3 "" H 11200 3600 50  0001 C CNN
	1    11200 3600
	1    0    0    -1
$EndComp
$Comp
L ERICA:TEST TP4
U 1 1 4C21BA0C
P 11200 4400
F 0 "TP4" H 11300 4500 50  0000 C CNN
F 1 "GND TP" H 11300 4300 50  0000 C CNN
F 2 "" H 11200 4400 50  0001 C CNN
F 3 "" H 11200 4400 50  0001 C CNN
	1    11200 4400
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 6700 14500 6700
Text HLabel 1050 6700 0    50   Input ~ 0
+5V
Text Label 2100 6700 0    50   ~ 0
+5V
Wire Wire Line
	1900 7000 14500 7000
Text HLabel 1050 7000 0    50   Input ~ 0
+3V3
Text Label 2100 7000 0    50   ~ 0
+3V3
Wire Wire Line
	1900 7300 14500 7300
Text HLabel 1050 7300 0    50   BiDi ~ 0
GND
Text Label 2100 7300 0    50   ~ 0
GND
Wire Wire Line
	1900 7600 14500 7600
Text HLabel 1050 7600 0    50   Input ~ 0
DBG_TX
Text Label 2100 7600 0    50   ~ 0
DBG_TX
Wire Wire Line
	1900 7900 14500 7900
Text HLabel 1050 7900 0    50   Output ~ 0
DBG_RX
Text Label 2100 7900 0    50   ~ 0
DBG_RX
Wire Wire Line
	1900 8200 14500 8200
Text HLabel 1050 8200 0    50   Output ~ 0
MASTER_RESET
Text Label 2100 8200 0    50   ~ 0
MASTER_RESET
Wire Wire Line
	1900 8500 14500 8500
Text HLabel 1050 8500 0    50   BiDi ~ 0
I2C_SDA
Text Label 2100 8500 0    50   ~ 0
I2C_SDA
Wire Wire Line
	1900 8800 14500 8800
Text HLabel 1050 8800 0    50   BiDi ~ 0
I2C_SCL
Text Label 2100 8800 0    50   ~ 0
I2C_SCL
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
