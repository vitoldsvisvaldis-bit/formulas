EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 3 10
Title "MASTER — ATmega4809 / Gateway / Control"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
MASTER CONTROL: ATmega4809 / deterministic control / gateway / watchdog
$Comp
L ERICA:ATmega4809 U1
U 1 1 B0337860
P 6500 4300
F 0 "U1" H 6600 4400 50  0000 C CNN
F 1 "ATmega4809 MASTER" H 6600 4200 50  0000 C CNN
F 2 "" H 6500 4300 50  0001 C CNN
F 3 "" H 6500 4300 50  0001 C CNN
	1    6500 4300
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J1
U 1 1 C61BB557
P 9800 2600
F 0 "J1" H 9900 2700 50  0000 C CNN
F 1 "UPDI / DEBUG" H 9900 2500 50  0000 C CNN
F 2 "" H 9800 2600 50  0001 C CNN
F 3 "" H 9800 2600 50  0001 C CNN
	1    9800 2600
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J2
U 1 1 DB349F8B
P 9800 4000
F 0 "J2" H 9900 4100 50  0000 C CNN
F 1 "RASPBERRY PI UART" H 9900 3900 50  0000 C CNN
F 2 "" H 9800 4000 50  0001 C CNN
F 3 "" H 9800 4000 50  0001 C CNN
	1    9800 4000
	1    0    0    -1
$EndComp
$Comp
L ERICA:RS485 U2
U 1 1 BC39748A
P 9800 5600
F 0 "U2" H 9900 5700 50  0000 C CNN
F 1 "RS485 FIELD" H 9900 5500 50  0000 C CNN
F 2 "" H 9800 5600 50  0001 C CNN
F 3 "" H 9800 5600 50  0001 C CNN
	1    9800 5600
	1    0    0    -1
$EndComp
Wire Wire Line
	2500 2100 5600 2100
Text Label 2650 2100 0    50   ~ 0
+5V
Text HLabel 1050 2100 0    50   Input ~ 0
+5V
Wire Wire Line
	2500 2350 5600 2350
Text Label 2650 2350 0    50   ~ 0
+3V3
Text HLabel 1050 2350 0    50   Input ~ 0
+3V3
Wire Wire Line
	2500 2600 5600 2600
Text Label 2650 2600 0    50   ~ 0
GND
Text HLabel 1050 2600 0    50   BiDi ~ 0
GND
Wire Wire Line
	2500 3050 5600 3050
Text Label 2650 3050 0    50   ~ 0
I2C_SDA
Text HLabel 1050 3050 0    50   BiDi ~ 0
I2C_SDA
Wire Wire Line
	2500 3300 5600 3300
Text Label 2650 3300 0    50   ~ 0
I2C_SCL
Text HLabel 1050 3300 0    50   BiDi ~ 0
I2C_SCL
Wire Wire Line
	2500 4100 5600 4100
Text Label 2650 4100 0    50   ~ 0
PI_TX
Text HLabel 1050 4100 0    50   Output ~ 0
PI_TX
Wire Wire Line
	2500 4350 5600 4350
Text Label 2650 4350 0    50   ~ 0
PI_RX
Text HLabel 1050 4350 0    50   Input ~ 0
PI_RX
Wire Wire Line
	2500 5600 5600 5600
Text Label 2650 5600 0    50   ~ 0
RS485_A
Text HLabel 1050 5600 0    50   BiDi ~ 0
RS485_A
Wire Wire Line
	2500 5850 5600 5850
Text Label 2650 5850 0    50   ~ 0
RS485_B
Text HLabel 1050 5850 0    50   BiDi ~ 0
RS485_B
Wire Wire Line
	2500 6500 5600 6500
Text Label 2650 6500 0    50   ~ 0
MASTER_RESET
Text HLabel 1050 6500 0    50   Input ~ 0
MASTER_RESET
Wire Wire Line
	2500 7000 5600 7000
Text Label 2650 7000 0    50   ~ 0
DBG_TX
Text HLabel 1050 7000 0    50   Output ~ 0
DBG_TX
Wire Wire Line
	2500 7250 5600 7250
Text Label 2650 7250 0    50   ~ 0
DBG_RX
Text HLabel 1050 7250 0    50   Input ~ 0
DBG_RX
Text Notes 700 8300 0    62   ~ 0
MASTER responsibilities: deterministic cycle, watchdog, interlocks, node supervision, local fallback.
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
