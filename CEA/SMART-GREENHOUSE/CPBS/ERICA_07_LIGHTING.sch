EESchema Schematic File Version 4
LIBS:ERICA_ROOT-cache
EELAYER 29 0
EELAYER END
$Descr A3 16535 11693
encoding utf-8
Sheet 8 10
Title "LIGHTING / PWM"
Date "2026-09-26"
Rev "0.1"
Comp "Golden Greens Crop / ERICAOS"
Comment1 "Canonical engineering baseline"
Comment2 "One enclosure / one motherboard / distributed local MCU"
Comment3 "Historical firmware pins are evidence only"
Comment4 "Verify MPN / package / protection / ratings before fabrication"
$EndDescr
Text Notes 700 800 0    80   ~ 0
LIGHTING DOMAIN — multiple PWM channels
$Comp
L ERICA:ATmega328P U1
U 1 1 9BADA4A1
P 3500 3200
F 0 "U1" H 3600 3300 50  0000 C CNN
F 1 "LIGHT01" H 3600 3100 50  0000 C CNN
F 2 "" H 3500 3200 50  0001 C CNN
F 3 "" H 3500 3200 50  0001 C CNN
	1    3500 3200
	1    0    0    -1
$EndComp
$Comp
L ERICA:DRIVER Q1
U 1 1 4B7F07E6
P 6900 2200
F 0 "Q1" H 7000 2300 50  0000 C CNN
F 1 "LIGHT DRIVER 01" H 7000 2100 50  0000 C CNN
F 2 "" H 6900 2200 50  0001 C CNN
F 3 "" H 6900 2200 50  0001 C CNN
	1    6900 2200
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 7200 14500 7200
Text HLabel 1050 7200 0    50   Input ~ 0
LIGHT_PWM_01
Text Label 2100 7200 0    50   ~ 0
LIGHT_PWM_01
$Comp
L ERICA:DRIVER Q2
U 1 1 0EAD5018
P 9400 2200
F 0 "Q2" H 9500 2300 50  0000 C CNN
F 1 "LIGHT DRIVER 02" H 9500 2100 50  0000 C CNN
F 2 "" H 9400 2200 50  0001 C CNN
F 3 "" H 9400 2200 50  0001 C CNN
	1    9400 2200
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 7520 14500 7520
Text HLabel 1050 7520 0    50   Input ~ 0
LIGHT_PWM_02
Text Label 2100 7520 0    50   ~ 0
LIGHT_PWM_02
$Comp
L ERICA:DRIVER Q3
U 1 1 0C2D26A5
P 11900 2200
F 0 "Q3" H 12000 2300 50  0000 C CNN
F 1 "LIGHT DRIVER 03" H 12000 2100 50  0000 C CNN
F 2 "" H 11900 2200 50  0001 C CNN
F 3 "" H 11900 2200 50  0001 C CNN
	1    11900 2200
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 7840 14500 7840
Text HLabel 1050 7840 0    50   Input ~ 0
LIGHT_PWM_03
Text Label 2100 7840 0    50   ~ 0
LIGHT_PWM_03
$Comp
L ERICA:DRIVER Q4
U 1 1 FA66811F
P 6900 3900
F 0 "Q4" H 7000 4000 50  0000 C CNN
F 1 "LIGHT DRIVER 04" H 7000 3800 50  0000 C CNN
F 2 "" H 6900 3900 50  0001 C CNN
F 3 "" H 6900 3900 50  0001 C CNN
	1    6900 3900
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 8160 14500 8160
Text HLabel 1050 8160 0    50   Input ~ 0
LIGHT_PWM_04
Text Label 2100 8160 0    50   ~ 0
LIGHT_PWM_04
$Comp
L ERICA:DRIVER Q5
U 1 1 42BF15D5
P 9400 3900
F 0 "Q5" H 9500 4000 50  0000 C CNN
F 1 "LIGHT DRIVER 05" H 9500 3800 50  0000 C CNN
F 2 "" H 9400 3900 50  0001 C CNN
F 3 "" H 9400 3900 50  0001 C CNN
	1    9400 3900
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 8480 14500 8480
Text HLabel 1050 8480 0    50   Input ~ 0
LIGHT_PWM_05
Text Label 2100 8480 0    50   ~ 0
LIGHT_PWM_05
$Comp
L ERICA:DRIVER Q6
U 1 1 E4A3165B
P 11900 3900
F 0 "Q6" H 12000 4000 50  0000 C CNN
F 1 "LIGHT DRIVER 06" H 12000 3800 50  0000 C CNN
F 2 "" H 11900 3900 50  0001 C CNN
F 3 "" H 11900 3900 50  0001 C CNN
	1    11900 3900
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 8800 14500 8800
Text HLabel 1050 8800 0    50   Input ~ 0
LIGHT_PWM_06
Text Label 2100 8800 0    50   ~ 0
LIGHT_PWM_06
$Comp
L ERICA:DRIVER Q7
U 1 1 5B39FFF1
P 6900 5600
F 0 "Q7" H 7000 5700 50  0000 C CNN
F 1 "LIGHT DRIVER 07" H 7000 5500 50  0000 C CNN
F 2 "" H 6900 5600 50  0001 C CNN
F 3 "" H 6900 5600 50  0001 C CNN
	1    6900 5600
	1    0    0    -1
$EndComp
Wire Wire Line
	1900 9120 14500 9120
Text HLabel 1050 9120 0    50   Input ~ 0
LIGHT_PWM_07
Text Label 2100 9120 0    50   ~ 0
LIGHT_PWM_07
Text Notes 700 10800 0    55   ~ 0
Generated ERICA schematic baseline — verify electrical details in KiCad before PCB.
$EndSCHEMATC
