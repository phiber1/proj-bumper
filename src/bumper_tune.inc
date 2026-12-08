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
NOTE_GAP        equ     250             ; (loops: 1/60 s)

; (the loops a note lasts: the two-voice loop is 60 cycles: 14,915 loops
; a second)
Q               equ     14915*60/TEMPO
W               equ     4*Q
H               equ     2*Q
E               equ     Q/2
S               equ     Q/4
DH              equ     3*Q
DQ              equ     3*Q/2
DE              equ     3*Q/4
TE              equ     Q/3

; the notes (each voice's phase step: f * 65536 * 60 / 894,886)
NONE            equ     0
C3              equ     575             ;   130.8 Hz
CS3             equ     609             ;   138.6 Hz
D3              equ     645             ;   146.8 Hz
DS3             equ     684             ;   155.6 Hz
E3              equ     724             ;   164.8 Hz
F3              equ     767             ;   174.6 Hz
FS3             equ     813             ;   185.0 Hz
G3              equ     861             ;   196.0 Hz
GS3             equ     912             ;   207.7 Hz
A3              equ     967             ;   220.0 Hz
AS3             equ     1024            ;   233.1 Hz
B3              equ     1085            ;   246.9 Hz
C4              equ     1150            ;   261.6 Hz
CS4             equ     1218            ;   277.2 Hz
D4              equ     1290            ;   293.7 Hz
DS4             equ     1367            ;   311.1 Hz
E4              equ     1448            ;   329.6 Hz
F4              equ     1535            ;   349.2 Hz
FS4             equ     1626            ;   370.0 Hz
G4              equ     1722            ;   392.0 Hz
GS4             equ     1825            ;   415.3 Hz
A4              equ     1933            ;   440.0 Hz
AS4             equ     2048            ;   466.2 Hz
B4              equ     2170            ;   493.9 Hz
C5              equ     2299            ;   523.3 Hz
CS5             equ     2436            ;   554.4 Hz
D5              equ     2581            ;   587.3 Hz
DS5             equ     2734            ;   622.3 Hz
E5              equ     2897            ;   659.3 Hz
F5              equ     3069            ;   698.5 Hz
FS5             equ     3252            ;   740.0 Hz
G5              equ     3445            ;   784.0 Hz
GS5             equ     3650            ;   830.6 Hz
A5              equ     3867            ;   880.0 Hz
AS5             equ     4097            ;   932.3 Hz
B5              equ     4340            ;   987.8 Hz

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
