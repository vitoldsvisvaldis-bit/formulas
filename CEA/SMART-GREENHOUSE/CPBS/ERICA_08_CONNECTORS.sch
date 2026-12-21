EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 9 10
Title "FIELD / SERVICE / EXPANSION CONNECTORS"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
FIELD / SERVICE / EXPANSION CONNECTORS — put field connectors on PCB edges
$Comp
L ERICA:HEADER J1
U 1 1 F2644AF7
P 2300 2200
F 0 "J1" H 2400 2300 50  0000 C CNN
F 1 "24V POWER" H 2400 2100 50  0000 C CNN
F 2 "" H 2300 2200 50  0001 C CNN
F 3 "" H 2300 2200 50  0001 C CNN
	1    2300 2200
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J2
U 1 1 B05E63D8
P 5600 2200
F 0 "J2" H 5700 2300 50  0000 C CNN
F 1 "RS485" H 5700 2100 50  0000 C CNN
F 2 "" H 5600 2200 50  0001 C CNN
F 3 "" H 5600 2200 50  0001 C CNN
	1    5600 2200
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J3
U 1 1 A6453D4D
P 8900 2200
F 0 "J3" H 9000 2300 50  0000 C CNN
F 1 "I2C SERVICE" H 9000 2100 50  0000 C CNN
F 2 "" H 8900 2200 50  0001 C CNN
F 3 "" H 8900 2200 50  0001 C CNN
	1    8900 2200
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J4
U 1 1 5DC81BD1
P 12200 2200
F 0 "J4" H 12300 2300 50  0000 C CNN
F 1 "PI UART" H 12300 2100 50  0000 C CNN
F 2 "" H 12200 2200 50  0001 C CNN
F 3 "" H 12200 2200 50  0001 C CNN
	1    12200 2200
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J5
U 1 1 73DC0E4D
P 2300 4800
F 0 "J5" H 2400 4900 50  0000 C CNN
F 1 "ENV" H 2400 4700 50  0000 C CNN
F 2 "" H 2300 4800 50  0001 C CNN
F 3 "" H 2300 4800 50  0001 C CNN
	1    2300 4800
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J6
U 1 1 CEB15056
P 5600 4800
F 0 "J6" H 5700 4900 50  0000 C CNN
F 1 "WATER" H 5700 4700 50  0000 C CNN
F 2 "" H 5600 4800 50  0001 C CNN
F 3 "" H 5600 4800 50  0001 C CNN
	1    5600 4800
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J7
U 1 1 EF0FDC50
P 9000 4800
F 0 "J7" H 9100 4900 50  0000 C CNN
F 1 "DIGITAL INPUTS" H 9100 4700 50  0000 C CNN
F 2 "" H 9000 4800 50  0001 C CNN
F 3 "" H 9000 4800 50  0001 C CNN
	1    9000 4800
	1    0    0    -1
$EndComp
$Comp
L ERICA:HEADER J8
U 1 1 21B4D0D3
P 12400 4800
F 0 "J8" H 12500 4900 50  0000 C CNN
F 1 "ACTUATORS" H 12500 4700 50  0000 C CNN
F 2 "" H 12400 4800 50  0001 C CNN
F 3 "" H 12400 4800 50  0001 C CNN
	1    12400 4800
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 7800 14500 7800
Text HLabel 1050 7800 0    50   Input ~ 0
+24V_FIELD
Text Label 2100 7800 0    50   ~ 0
+24V_FIELD
Wire Wire Line
	1900 8080 14500 8080
Text HLabel 1050 8080 0    50   Input ~ 0
+5V
Text Label 2100 8080 0    50   ~ 0
+5V
Wire Wire Line
	1900 8360 14500 8360
Text HLabel 1050 8360 0    50   Input ~ 0
+3V3
Text Label 2100 8360 0    50   ~ 0
+3V3
Wire Wire Line
	1900 8640 14500 8640
Text HLabel 1050 8640 0    50   BiDi ~ 0
GND
Text Label 2100 8640 0    50   ~ 0
GND
Wire Wire Line
	1900 8920 14500 8920
Text HLabel 1050 8920 0    50   BiDi ~ 0
I2C_SDA
Text Label 2100 8920 0    50   ~ 0
I2C_SDA
Wire Wire Line
	1900 9200 14500 9200
Text HLabel 1050 9200 0    50   BiDi ~ 0
I2C_SCL
Text Label 2100 9200 0    50   ~ 0
I2C_SCL
Wire Wire Line
	1900 9480 14500 9480
Text HLabel 1050 9480 0    50   BiDi ~ 0
RS485_A
Text Label 2100 9480 0    50   ~ 0
RS485_A
Wire Wire Line
	1900 9760 14500 9760
Text HLabel 1050 9760 0    50   BiDi ~ 0
RS485_B
Text Label 2100 9760 0    50   ~ 0
RS485_B
Wire Wire Line
	1900 10040 14500 10040
Text HLabel 1050 10040 0    50   Output ~ 0
PI_TX
Text Label 2100 10040 0    50   ~ 0
PI_TX
Wire Wire Line
	1900 10320 14500 10320
Text HLabel 1050 10320 0    50   Input ~ 0
PI_RX
Text Label 2100 10320 0    50   ~ 0
PI_RX
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
