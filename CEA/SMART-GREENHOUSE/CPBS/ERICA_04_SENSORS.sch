EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 5 10
Title "SENSORS / ANALOG / ENVIRONMENT"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
SENSOR DOMAIN — environment + water chemistry + discrete level
$Comp
L ERICA:SENSOR J1
U 1 1 8B6E4F3A
P 2400 2200
F 0 "J1" H 2500 2300 50  0000 C CNN
F 1 "DHT22 #1" H 2500 2100 50  0000 C CNN
F 2 "" H 2400 2200 50  0001 C CNN
F 3 "" H 2400 2200 50  0001 C CNN
	1    2400 2200
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J2
U 1 1 1D6D39FB
P 2400 3300
F 0 "J2" H 2500 3400 50  0000 C CNN
F 1 "DHT22 #2" H 2500 3200 50  0000 C CNN
F 2 "" H 2400 3300 50  0001 C CNN
F 3 "" H 2400 3300 50  0001 C CNN
	1    2400 3300
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J3
U 1 1 D30DAE44
P 2400 4400
F 0 "J3" H 2500 4500 50  0000 C CNN
F 1 "DS18B20 BUS" H 2500 4300 50  0000 C CNN
F 2 "" H 2400 4400 50  0001 C CNN
F 3 "" H 2400 4400 50  0001 C CNN
	1    2400 4400
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J4
U 1 1 09ACE141
P 2400 5500
F 0 "J4" H 2500 5600 50  0000 C CNN
F 1 "LEVEL CONTACT" H 2500 5400 50  0000 C CNN
F 2 "" H 2400 5500 50  0001 C CNN
F 3 "" H 2400 5500 50  0001 C CNN
	1    2400 5500
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J5
U 1 1 F70CA733
P 6500 2200
F 0 "J5" H 6600 2300 50  0000 C CNN
F 1 "pH AFE" H 6600 2100 50  0000 C CNN
F 2 "" H 6500 2200 50  0001 C CNN
F 3 "" H 6500 2200 50  0001 C CNN
	1    6500 2200
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J6
U 1 1 B07B3BC9
P 6500 3300
F 0 "J6" H 6600 3400 50  0000 C CNN
F 1 "TDS AFE" H 6600 3200 50  0000 C CNN
F 2 "" H 6500 3300 50  0001 C CNN
F 3 "" H 6500 3300 50  0001 C CNN
	1    6500 3300
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J7
U 1 1 4AF0FA4C
P 6500 4400
F 0 "J7" H 6600 4500 50  0000 C CNN
F 1 "EC AFE" H 6600 4300 50  0000 C CNN
F 2 "" H 6500 4400 50  0001 C CNN
F 3 "" H 6500 4400 50  0001 C CNN
	1    6500 4400
	1    0    0    -1
$EndComp
$Comp
L ERICA:SENSOR J8
U 1 1 F5B14E98
P 6500 5500
F 0 "J8" H 6600 5600 50  0000 C CNN
F 1 "GAS AFE" H 6600 5400 50  0000 C CNN
F 2 "" H 6500 5500 50  0001 C CNN
F 3 "" H 6500 5500 50  0001 C CNN
	1    6500 5500
	1    0    0    -1
$EndComp
$Comp
L ERICA:ADC U1
U 1 1 093A83CE
P 10100 3000
F 0 "U1" H 10200 3100 50  0000 C CNN
F 1 "ADS1115 #1" H 10200 2900 50  0000 C CNN
F 2 "" H 10100 3000 50  0001 C CNN
F 3 "" H 10100 3000 50  0001 C CNN
	1    10100 3000
	1    0    0    -1
$EndComp
$Comp
L ERICA:ADC U2
U 1 1 70185222
P 12400 3000
F 0 "U2" H 12500 3100 50  0000 C CNN
F 1 "ADS1115 #2" H 12500 2900 50  0000 C CNN
F 2 "" H 12400 3000 50  0001 C CNN
F 3 "" H 12400 3000 50  0001 C CNN
	1    12400 3000
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 7600 14500 7600
Text HLabel 1050 7600 0    50   Input ~ 0
+5V
Text Label 2100 7600 0    50   ~ 0
+5V
Wire Wire Line
	1900 7860 14500 7860
Text HLabel 1050 7860 0    50   Input ~ 0
+3V3
Text Label 2100 7860 0    50   ~ 0
+3V3
Wire Wire Line
	1900 8120 14500 8120
Text HLabel 1050 8120 0    50   BiDi ~ 0
GND
Text Label 2100 8120 0    50   ~ 0
GND
Wire Wire Line
	1900 8380 14500 8380
Text HLabel 1050 8380 0    50   BiDi ~ 0
I2C_SDA
Text Label 2100 8380 0    50   ~ 0
I2C_SDA
Wire Wire Line
	1900 8640 14500 8640
Text HLabel 1050 8640 0    50   BiDi ~ 0
I2C_SCL
Text Label 2100 8640 0    50   ~ 0
I2C_SCL
Wire Wire Line
	1900 8900 14500 8900
Text HLabel 1050 8900 0    50   BiDi ~ 0
ONEWIRE_DQ
Text Label 2100 8900 0    50   ~ 0
ONEWIRE_DQ
Wire Wire Line
	1900 9160 14500 9160
Text HLabel 1050 9160 0    50   Input ~ 0
DI_LEVEL
Text Label 2100 9160 0    50   ~ 0
DI_LEVEL
Wire Wire Line
	1900 9420 14500 9420
Text HLabel 1050 9420 0    50   Input ~ 0
AI_PH
Text Label 2100 9420 0    50   ~ 0
AI_PH
Wire Wire Line
	1900 9680 14500 9680
Text HLabel 1050 9680 0    50   Input ~ 0
AI_TDS
Text Label 2100 9680 0    50   ~ 0
AI_TDS
Wire Wire Line
	1900 9940 14500 9940
Text HLabel 1050 9940 0    50   Input ~ 0
AI_EC
Text Label 2100 9940 0    50   ~ 0
AI_EC
Wire Wire Line
	1900 10200 14500 10200
Text HLabel 1050 10200 0    50   Input ~ 0
AI_GAS
Text Label 2100 10200 0    50   ~ 0
AI_GAS
Text Notes 700 10500 0    60   ~ 0
pH/TDS/EC/GAS require range/protection/filtering/calibration review before routing.
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
