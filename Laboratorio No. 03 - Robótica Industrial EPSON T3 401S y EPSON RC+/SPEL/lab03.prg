' Rutina Doble Caballo Alternado (Matriz 6x5, 240 mm x 192 mm entre centros)
Global Integer rutaH1(30)
Global Integer rutaH2(30)

Function main
    Motor On
    Power Low
    Speed 35
    Accel 35, 35

    Tool 1
    Home
    LimZ 0

    Call InitRutas
    Pallet 1, P0, P1, P2, 6, 5

    Integer posH1, posH2, i
    posH1 = rutaH1(0)
    posH2 = rutaH2(0)

    Print "INICIO RUTINA DOBLE CABALLO (6x5)"
    Print "Huevo 1 inicia en: ", posH1, " | Huevo 2 inicia en: ", posH2

    For i = 1 To 29
        Print "Paso ", i, " de 29"

        ' Turno Huevo 1
        Jump Pallet(1, posH1) +Z(40)
        Call AgarrarHuevo
        Jump Pallet(1, rutaH1(i)) +Z(40)
        Call SoltarHuevo
        posH1 = rutaH1(i)

        ' Turno Huevo 2
        Jump Pallet(1, posH2) +Z(40)
        Call AgarrarHuevo
        Jump Pallet(1, rutaH2(i)) +Z(40)
        Call SoltarHuevo
        posH2 = rutaH2(i)
    Next

    Home
    Print "RUTINA COMPLETADA CON EXITO"
Fend

Function AgarrarHuevo
    ' Activa salida digital DO_09 (ajusta a Off 9 si tu electroválvula es de lógica negada)
    On 9
    ' Espera confirmación en entrada digital DI_09 (ajusta = On / = Off según tu sensor o switch)
    Wait Sw(9) = On, 1.5
    Wait 0.25
Fend

Function SoltarHuevo
    ' Desactiva salida digital DO_09
    Off 9
    Wait Sw(9) = Off, 1.5
    Wait 0.25
Fend

Function InitRutas
    rutaH1(0) = 25
    rutaH2(0) = 6
    rutaH1(1) = 14
    rutaH2(1) = 17
    rutaH1(2) = 1
    rutaH2(2) = 30
    rutaH1(3) = 9
    rutaH2(3) = 22
    rutaH1(4) = 5
    rutaH2(4) = 26
    rutaH1(5) = 18
    rutaH2(5) = 13
    rutaH1(6) = 29
    rutaH2(6) = 2
    rutaH1(7) = 21
    rutaH2(7) = 10
    rutaH1(8) = 13
    rutaH2(8) = 18
    rutaH1(9) = 2
    rutaH2(9) = 29
    rutaH1(10) = 10
    rutaH2(10) = 21
    rutaH1(11) = 6
    rutaH2(11) = 25
    rutaH1(12) = 17
    rutaH2(12) = 14
    rutaH1(13) = 30
    rutaH2(13) = 1
    rutaH1(14) = 22
    rutaH2(14) = 9
    rutaH1(15) = 26
    rutaH2(15) = 5
    rutaH1(16) = 15
    rutaH2(16) = 16
    rutaH1(17) = 7
    rutaH2(17) = 24
    rutaH1(18) = 20
    rutaH2(18) = 11
    rutaH1(19) = 28
    rutaH2(19) = 3
    rutaH1(20) = 24
    rutaH2(20) = 7
    rutaH1(21) = 11
    rutaH2(21) = 20
    rutaH1(22) = 3
    rutaH2(22) = 28
    rutaH1(23) = 16
    rutaH2(23) = 15
    rutaH1(24) = 8
    rutaH2(24) = 23
    rutaH1(25) = 19
    rutaH2(25) = 12
    rutaH1(26) = 27
    rutaH2(26) = 4
    rutaH1(27) = 23
    rutaH2(27) = 8
    rutaH1(28) = 12
    rutaH2(28) = 19
    rutaH1(29) = 4
    rutaH2(29) = 27
Fend
