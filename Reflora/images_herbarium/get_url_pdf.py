# -*- coding: utf-8 -*-
import re
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

def api_codigo_de_barras(file_temp):
    with open('input.txt', 'r') as file:
        codes = file.readlines()

    i = 1
    total_pages = len(codes)
    for code in codes:
        parameters = {
            "quantidadeResultado": "20",
            "apenasComImagens": "on",
            "codigoBarra": code,
            "modoConsulta": "LISTAGEM",
        }
        url = ('https://floradobrasil.jbrj.gov.br/reflora/herbarioVirtual/ConsultaPublicoHVUC'
               '/BemVindoConsultaPublicaHVConsultar.do')
        response = requests.get(url=url, params=parameters)
        scraping_page(response, file_temp, i, total_pages)
        i += 1


def api_herbarioOrigem(file_temp):
    i = 1
    total_pages = 1221  # 1197
    for page in range(1, total_pages + 1):
        parameters = {
            "quantidadeResultado": "50",
            "apenasComImagens": "on",
            "d-16544-p": str(page),
            "d-16544-t": "testemunhos",
            "modoConsulta": "LISTAGEM",
            "herbarioOrigem": "MG"
        }
        url = ('https://floradobrasil.jbrj.gov.br/reflora/herbarioVirtual/ConsultaPublicoHVUC'
               '/BemVindoConsultaPublicaHVConsultar.do')
        response = requests.get(url=url, params=parameters)
        scraping_page(response, file_temp, i, total_pages)
        i += 1


def scraping_page(response, file_temp, i, total_pages):
    error = True
    while error:
        try:
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, "html.parser")
                table = soup.find('table', {'id': 'row'}).tbody
                lines = table.find_all("tr")

                for line in lines:
                    # codigoBarra
                    codigo = line.find('div', {'class': "codigoBarra"}).text

                    # idFigura
                    img = line.find('img', {"class": "miniatura"})
                    try:
                        idFigura = img.get('onclick')
                        idFigura = re.search(r"\?idFigura=(\d+)'\)", idFigura).group(1)
                    except AttributeError:
                        idFigura = ''

                    # idTestemunho
                    a = line.find('a')
                    try:
                        idTestemunho = a.get('onclick')
                        idTestemunho = re.search(r"recuperarDadosTestemunho\((\d+)\)", idTestemunho).group(1)
                    except AttributeError:
                        idTestemunho = ''

                    # url_pdf
                    if idFigura != '' and idTestemunho != '':
                        url_pdf = f'https://reflora.jbrj.gov.br/reflora/herbarioVirtual/ConsultaPublicoHVUC' \
                                  f'/ResultadoDaConsultaRelatorioFigura.do?idFigura={idFigura}&' \
                                  f'idTestemunho={idTestemunho} '
                    else:
                        url_pdf = ''

                    # url image
                    img = line.find('img', {"class": "miniatura"})
                    try:
                        url_image = img.get('onclick')
                        url_image = url_image.replace("criarPopUp('", "https://reflora.jbrj.gov.br").replace("')", "")
                    except AttributeError:
                        url_image = ''

                    # url information
                    if idTestemunho != '':
                        url_information = (f'https://reflora.jbrj.gov.br/reflora/herbarioVirtual'
                                           f'/ConsultaPublicoHVUC/ConsultaPublicoHVUC.do?idTestemunho={idTestemunho}')
                    else:
                        url_information = ''

                    # save
                    tsv_final = f'{codigo}\t{idFigura}\t{idTestemunho}\t{url_pdf}\t{url_image}\t{url_information}\n'
                    with open(file_temp, 'a') as saida:
                        saida.write(tsv_final)

                print(f'página:{i} de {total_pages}')
                error = False
            else:
                print(f"response status {response.status_code}")
                time.sleep(5)
        except requests.exceptions.HTTPError as errh:
            print(f"Error HTTP: {errh}")
            time.sleep(5)
        except requests.exceptions.ConnectionError as errc:
            print(f"Error connection: {errc}")
            time.sleep(5)
        except requests.exceptions.Timeout as errt:
            print(f"Error timeout: {errt}")
            time.sleep(5)
        except requests.exceptions.RequestException as err:
            print(f"Error request: {err}")
            time.sleep(5)


file_temp = 'output-image-log.tsv'
with open(file_temp, 'w') as saida:
    saida.write(f'codigo\tidFigura\tidTestemunho\turl_pdf\turl_image\turl_information\n')

# api_herbarioOrigem(file_temp)
api_codigo_de_barras(file_temp)

data = pd.read_csv(file_temp, sep='\t', header=None)
data = data.drop_duplicates(keep='first')
data.to_excel('output-image.xlsx', index=False, header=False)
