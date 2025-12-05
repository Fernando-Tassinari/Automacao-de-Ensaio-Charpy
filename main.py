import botao_lib as botao
from encoder_lib import EncoderIncrementalHD
from lcd_api import LcdApi
from pico_i2c_lcd import I2cLcd
from machine import I2C, Pin
from calibra_lib import calibraLib
import time
import math

#Inicializar calibragem
calibra = calibraLib("carlos.txt", 320)

# Inicializar encoder
encoder = EncoderIncrementalHD(pin_a=18, pin_b=17, pulsos_por_volta=1200)

# Configurar LCD
I2C_ADDR = 0x27
I2C_NUM_ROWS = 2
I2C_NUM_COLS = 16

# Configuração do botão principal - porta 22
botao.configurar_botao(21)

# Botão da porta 21 removido

# Inicializar I2C e LCD
i2c = I2C(0, sda=Pin(0), scl=Pin(1), freq=400000)
lcd = I2cLcd(i2c, I2C_ADDR, I2C_NUM_ROWS, I2C_NUM_COLS)

# Declarar pino 20 como HIGH
led_pin = Pin(20, Pin.OUT)
led_pin.value(1)


# Funções declaradas internamente

def pts(linha1, linha2 = ""):
    """
    Printa no LCD de acordo com o que houver nas duas linhas da função

    Args:
        linha1 (str): Texto para a primeira linha do LCD
        linha2 (str): Texto para a segunda linha do LCD
    """
    lcd.move_to(0, 0)
    lcd.putstr(linha1+" "*(I2C_NUM_COLS-len(linha1)))
    lcd.move_to(0, 1)
    lcd.putstr(linha2+" "*(I2C_NUM_COLS-len(linha2)))

def aguardar_proximo_comando():
    """
    Aguarda comando na tela de resultados:
    - Clique simples: sair da tela
    - Pulso longo: reiniciar ensaio
    """
    while True:
        evento = botao.obter_evento()
        if evento == "CLIQUE_SIMPLES":
            return False  # Sai da tela de resultado
        elif evento == "PULSO_LONGO":
            pts("Novo Ensaio")
            encoder.resetar_posicao()
            time.sleep(1)
            pts("Medindo...")
            return True  # Reinicia o ensaio
        time.sleep(0.02)

menu_items = ["Energia", "Altura", "Redefinir", "Calibrar"]
current_item = 0

# Definições do ensaio
comprimento_pendulo = 0.25  # metros
massa_pendulo = 0.975  # quilogramas
gravidade = 9.81 # m/s^2

lcd.clear()
lcd.putstr("Iniciando...")
time.sleep(1)

previous_item = -1  # Inicializa para garantir atualização na primeira vez
while True:
    next_item = (current_item + 1) % len(menu_items)

    # Exibir item atual e próximo no LCD se mudou
    if previous_item != current_item:
        pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
        previous_item = current_item

    # CORREÇÃO: Usar a nova função de evento único
    evento = botao.obter_evento()
    
    # Verificar pulsação longa para execução
    if evento == "PULSO_LONGO":
        if current_item == 0: #! Código para o item "Energia"
            executando = True
            pts("Medindo", "energia...")
            while executando:
                #Obter informações do encoder
                maior_angulo_lido = encoder.obter_maior_angulo()

                # Verificar evento do botão
                evento = botao.obter_evento()

                if evento == "CLIQUE_SIMPLES":
                    pts("Retornando...")
                    time.sleep(1)
                    pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
                    break  # Sai do ensaio e volta ao menu principal

                if evento == "PULSO_LONGO":
                    valor_calibrado = calibra.valor() # Lê o valor calibrado do arquivo

                    if maior_angulo_lido < valor_calibrado:
                        if maior_angulo_lido > valor_calibrado/2:
                            # Calcula e exibe a energia absorvida pelo impacto
                            energia_absorvida = -2*massa_pendulo * comprimento_pendulo * gravidade * math.sin(math.radians(maior_angulo_lido/2)) * math.sin(math.radians((maior_angulo_lido-valor_calibrado)/2))

                            # Exibe resultado e aguarda resposta
                            pts(f"{energia_absorvida:.2f} J", f"{maior_angulo_lido:.2f}\xDF")
                            while True:
                                evento = botao.obter_evento()
                                if evento in ["CLIQUE_SIMPLES", "PULSO_LONGO"]:
                                    break
                            #    time.sleep(0.02)
                            pts("Medindo", "energia...")
                        else:
                            pts(f">={gravidade * comprimento_pendulo * massa_pendulo * (1 - math.cos(math.radians(valor_calibrado/2))):.2f} J", f"{maior_angulo_lido:.2f}\xDF")
                            while True:
                                evento = botao.obter_evento()
                                if evento in ["CLIQUE_SIMPLES", "PULSO_LONGO"]:
                                    break
                             #   time.sleep(0.02)
                            pts("Medindo", "energia...")
                    else:
                        pts("Erro: Energia", "final > inicial")
                        time.sleep(2)
                        pts("Medindo", "energia...")

                #time.sleep_ms(1) # Pausa para evitar sobrecarga do processador

        elif current_item == 1: #! Código para o item "Altura"
            executando = True
            pts("Medindo", "altura...")
            while executando:
                #Obter informações do encoder
                maior_angulo_lido = encoder.obter_maior_angulo()

                # Verificar evento do botão
                evento = botao.obter_evento()

                if evento == "CLIQUE_SIMPLES":
                    pts("Retornando...")
                    time.sleep(1)
                    pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
                    break  # Sai do ensaio e volta ao menu principal

                if evento == "PULSO_LONGO":
                    valor_calibrado = calibra.valor() # Lê o valor calibrado do arquivo
                    
                    # Calcula a altura inicial e final em centimetros
                    altura_inicial = 100 * comprimento_pendulo * (1 - math.cos(math.radians(valor_calibrado/2)))
                    altura_final = 100 * comprimento_pendulo * (1 - math.cos(math.radians(maior_angulo_lido - valor_calibrado/2)))
                    
                    # Exibe resultado e aguarda resposta
                    pts(f"hi: {altura_inicial:.2f}cm", f"hf: {altura_final:.2f}cm")
                    while True:
                        evento = botao.obter_evento()
                        if evento in ["CLIQUE_SIMPLES", "PULSO_LONGO"]:
                            break
                 #       time.sleep(0.02)
                    pts("Medindo", "altura...")

                #time.sleep_ms(100)

        elif current_item == 2: #! Código para o item "Redefinir"
            encoder.resetar_posicao()
            pts("Posicao", "redefinida")
            time.sleep(1)
            pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")

        elif current_item == 3: #! Código para o item "Calibrar"
            executando = False
            pts("Tem certeza que", "deseja calibrar?")
            
            while True:
                if evento := botao.obter_evento():
                    if evento == "PULSO_LONGO":
                        executando = True
                        pts("Calibrando...")
                        break
                    elif evento == "CLIQUE_SIMPLES":
                        pts("Cancelado")
                        time.sleep(1)
                        pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
                        break
                #time.sleep_ms(0.01)  # Sleep para reduzir sobrecarga
                
            while executando:
                maior_angulo_lido = encoder.obter_maior_angulo()
                
                if evento := botao.obter_evento():
                    if evento == "CLIQUE_SIMPLES":
                        calibra.escreveTemp(maior_angulo_lido)
                        pts(f"{maior_angulo_lido:.2f}\xDF", "Salvo")
                        time.sleep(0.5)
                        pts("Rearme e aperte", "o botao")
                        while True:
                            evento = botao.obter_evento()
                            if evento in ["CLIQUE_SIMPLES", "PULSO_LONGO"]:
                                encoder.resetar_posicao()
                                pts("Calibrando...")
                                break
                 #           time.sleep(0.02) # Sleep para reduzir sobrecarga
                        
                    elif evento == "PULSO_LONGO":
                        if calibra.tempCount() == 0:
                            pts("Deseja redefinir", "para o padrao?")
                            while True:
                                evento = botao.obter_evento()
                                if evento == "PULSO_LONGO":
                                    calibra.reset()
                                    pts("Redefinido para", f"{calibra.valor():.2f}\xDF")
                                    time.sleep(2)
                                    executando = False
                                    pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
                                    break
                                elif evento == "CLIQUE_SIMPLES":
                                    pts("Valor inalterado")
                                    time.sleep(1)
                                    pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
                                    pts("Calibrando...")
                                    break
                  #              time.sleep(0.02)  # Sleep para reduzir sobrecarga
                        else:
                            pts("Calibrado para", str(calibra.mediaGuarda()) + "\xDF")
                            time.sleep(1)
                            calibra.resetaTemp()
                            pts(f"> {menu_items[current_item]}", f"  {menu_items[next_item]}")
                            executando = False
                            
                #time.sleep(0.001)  # Garantir tempo de processamento adequado

    # Verificar pulso único para navegação
    elif evento == "CLIQUE_SIMPLES":
        current_item = (current_item + 1) % len(menu_items)

    # Sleep adequado para o funcionamento da máquina de estados
    time.sleep(0.02)
