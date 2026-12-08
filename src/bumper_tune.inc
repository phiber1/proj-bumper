; bumper_tune.inc: BUMPER JUMPER's tunes: edit freely.
;
; Two voices play at once (a melody and a bass, or a chord), the CPU
; wholly on them; SPACE still ends the title's tune.  Each line a note:
;
;   NOTE2   melody, bass, length     both voices (NONE: that one silent)
;   PAUSE2  length                   silence (a rest)
;   TUNE_END                         the tune's end
;
; Notes: C3 to B5, sharps as CS4 (C#4), DS4, FS4, GS4, AS4 ...  (no flats:
; Bb4 is AS4).  Lengths: W whole, H half, Q quarter, E eighth, S
; sixteenth; DH, DQ, DE dotted; TE a triplet eighth (three to a
; quarter).  TEMPO sets them all: the quarter note's length.  NOTE_GAP
; is the little silence ending each note, so repeated notes are heard
; apart (0: legato).

TEMPO           equ     140             ; quarter notes a minute
NOTE_GAP        equ     223             ; (loops: 1/60 s)

; (the loops a note lasts: the two-voice loop is 67 cycles: 13,357 loops
; a second)
Q               equ     13357*60/TEMPO
W               equ     4*Q
H               equ     2*Q
E               equ     Q/2
S               equ     Q/4
DH              equ     3*Q
DQ              equ     3*Q/2
DE              equ     3*Q/4
TE              equ     Q/3

; the notes (each voice's phase step: f * 65536 * 67 / 894,886)
NONE            equ     0
C3              equ     642             ;   130.8 Hz
CS3             equ     680             ;   138.6 Hz
D3              equ     720             ;   146.8 Hz
DS3             equ     763             ;   155.6 Hz
E3              equ     809             ;   164.8 Hz
F3              equ     857             ;   174.6 Hz
FS3             equ     908             ;   185.0 Hz
G3              equ     962             ;   196.0 Hz
GS3             equ     1019            ;   207.7 Hz
A3              equ     1079            ;   220.0 Hz
AS3             equ     1144            ;   233.1 Hz
B3              equ     1211            ;   246.9 Hz
C4              equ     1284            ;   261.6 Hz
CS4             equ     1360            ;   277.2 Hz
D4              equ     1441            ;   293.7 Hz
DS4             equ     1526            ;   311.1 Hz
E4              equ     1617            ;   329.6 Hz
F4              equ     1713            ;   349.2 Hz
FS4             equ     1815            ;   370.0 Hz
G4              equ     1923            ;   392.0 Hz
GS4             equ     2038            ;   415.3 Hz
A4              equ     2159            ;   440.0 Hz
AS4             equ     2287            ;   466.2 Hz
B4              equ     2423            ;   493.9 Hz
C5              equ     2568            ;   523.3 Hz
CS5             equ     2720            ;   554.4 Hz
D5              equ     2882            ;   587.3 Hz
DS5             equ     3053            ;   622.3 Hz
E5              equ     3235            ;   659.3 Hz
F5              equ     3427            ;   698.5 Hz
FS5             equ     3631            ;   740.0 Hz
G5              equ     3847            ;   784.0 Hz
GS5             equ     4075            ;   830.6 Hz
A5              equ     4318            ;   880.0 Hz
AS5             equ     4574            ;   932.3 Hz
B5              equ     4847            ;   987.8 Hz

NOTE2           macro   mel,bass,len
                fdb     mel, bass, (len)-NOTE_GAP
                fdb     0, 0, NOTE_GAP
                endm
PAUSE2          macro   len
                fdb     0, 0, len
                endm
TUNE_END        macro
                fdb     0, 0, 0
                endm

; ---- the title's tune (a placeholder: replace it with yours)
tune_title:
                NOTE2   G4, G3, E
                NOTE2   B4, G3, E
                NOTE2   D5, G3, E
                NOTE2   B4, G3, E
                NOTE2   C5, C4, E
                NOTE2   E5, C4, E
                NOTE2   D5, G3, E
                NOTE2   B4, G3, E
                NOTE2   A4, D4, E
                NOTE2   C5, D4, E
                NOTE2   B4, G3, E
                NOTE2   G4, G3, E
                NOTE2   A4, D4, E
                NOTE2   FS4, D4, E
                NOTE2   G4, G3, H
                TUNE_END

; ---- GAME OVER's tune (a placeholder: replace it with yours)
tune_over:
                NOTE2   D5, G3, E
                NOTE2   C5, FS3, E
                NOTE2   B4, F3, E
                NOTE2   A4, E3, E
                NOTE2   G4, D3, H
                TUNE_END

; ---- the secret bonus's fanfare (a season with no car destroyed and no
; crash: 5,000)
tune_secret:
                NOTE2   G4, D4, TE
                NOTE2   B4, G4, TE
                NOTE2   D5, B4, TE
                NOTE2   G5, D5, Q
                NOTE2   D5, B4, E
                NOTE2   G5, D5, DQ
                NOTE2   B5, G5, H
                TUNE_END
