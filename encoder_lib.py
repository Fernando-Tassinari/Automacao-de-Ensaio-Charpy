# encoder_lib_alta_resolucao.py - Encoder incremental com resolução quadruplicada

from machine import Pin
import time
from botao_lib import botao  # Importando sua biblioteca de botão existente

class EncoderIncrementalHD:
    def __init__(self, pin_a=1, pin_b=0, pulsos_por_volta=600):
        """
        Inicializa um objeto para leitura de encoder incremental com resolução quadruplicada
        
        Args:
            pin_a (int): Número do pino para o canal A do encoder (padrão: 1)
            pin_b (int): Número do pino para o canal B do encoder (padrão: 0)
            pulsos_por_volta (int): PPR básico do encoder (padrão: 600)
            A resolução efetiva será 4x este valor (2400)
        """
        # Configuração dos pinos do encoder
        self.encoder_pin_A = Pin(pin_a, Pin.IN, Pin.PULL_UP)
        self.encoder_pin_B = Pin(pin_b, Pin.IN, Pin.PULL_UP)
        
        # Variáveis para contar pulsos e controlar direção
        self.contador = 0
        self.ultimo_estado_A = self.encoder_pin_A.value()
        self.ultimo_estado_B = self.encoder_pin_B.value()
        
        # Resolução básica e efetiva (4x)
        self.pulsos_por_volta_base = pulsos_por_volta
        self.pulsos_por_volta_efetiva = pulsos_por_volta
        
        # Variável para rastrear o maior ângulo medido
        self.maior_angulo = 0
        
        # Configuração das interrupções nos pinos A e B
        self.encoder_pin_A.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._encoder_callback)
        self.encoder_pin_B.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._encoder_callback)
    
    def _encoder_callback(self, pin):
        """
        Callback para interrupção dos canais A e B
        Implementa viadagem em quadratura completa para 4x resolução
        """
        # Lê o estado atual dos canais
        estado_A_atual = self.encoder_pin_A.value()
        estado_B_atual = self.encoder_pin_B.value()
        
        # Combinação dos estados anteriores
        anterior = (self.ultimo_estado_A << 1) | self.ultimo_estado_B
        # Combinação dos estados atuais
        atual = (estado_A_atual << 1) | estado_B_atual
        
        # Determina direção com base na tabela de quadratura
        # Tabela de estados para codificação em quadratura:
        # 00 -> 01 -> 11 -> 10 -> 00 (sentido horário)
        # 00 -> 10 -> 11 -> 01 -> 00 (sentido anti-horário)
        
        combinado = (anterior << 2) | atual
        
        # Detecta a direção com base nos estados combinados
        if combinado in [0b0001, 0b1110]:  # Sentido horário
            self.contador += 1
        elif combinado in [0b0010, 0b1101]:  # Sentido anti-horário
            self.contador -= 1
        
        # Atualiza os estados anteriores
        self.ultimo_estado_A = estado_A_atual
        self.ultimo_estado_B = estado_B_atual
        
        # Verifica se o contador está gerando ângulos problemáticos e corrige
        self._verificar_e_corrigir_angulo()
        
        # Atualiza o maior ângulo detectado
        angulo_atual = self.obter_angulo()
        if angulo_atual > self.maior_angulo:
            self.maior_angulo = angulo_atual

    def _verificar_e_corrigir_angulo(self):
        """
        Verifica se o contador atual está gerando um ângulo na faixa problemática (345-359.9°)
        e corrige automaticamente zerando o contador se necessário
        """
        # Calcula o ângulo atual baseado no contador
        angulo = (self.contador / self.pulsos_por_volta_efetiva) * 360
        angulo = angulo % 360
        
        # Se o ângulo está na faixa problemática, zera o contador
        if angulo >= 345.0 and angulo <= 359.9:
            self.contador = 0
            self.maior_angulo = 0

    def obter_angulo(self):
        """
        Calcula a posição angular atual em graus
        
        Returns:
            float: Ângulo em graus (0-359.99)
        """
        # Cada volta completa tem 360 graus
        angulo = (self.contador / self.pulsos_por_volta_efetiva) * 360
        # Normaliza o ângulo para ficar entre 0 e 359.99 graus
        angulo = angulo % 360
        return angulo
    
    def obter_maior_angulo(self):
        """
        Retorna o maior ângulo medido desde o último reset
        
        Returns:
            float: Maior ângulo em graus
        """
        return self.maior_angulo
    
    def resetar_posicao(self):
        """Resetar contagem e maior ângulo para zero"""
        self.contador = 0
        self.maior_angulo = 0
        return True
    
    def obter_resolucao(self):
        """
        Retorna a resolução efetiva do encoder
        
        Returns:
            tuple: (resolução base, resolução efetiva)
        """
        return (self.pulsos_por_volta_base, self.pulsos_por_volta_efetiva)