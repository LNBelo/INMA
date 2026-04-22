import json
import requests
import pandas as pd
from bs4 import BeautifulSoup


def insert(df, line, column, value):
    invalid_value = ['Dado não informado', 'Dado não informado.', 'Sem informação', 'Sem informação.']

    if value in invalid_value:
        value = ''

    df.loc[line, column] = value


df = pd.read_excel('output-image.xlsx')
url_information = df['url_information']
lines = df.shape[0]

new_df = pd.DataFrame(columns=["Código de Barra", "idTestemunho", "Nome Científico", "Coletor Principal",
                               "Outros Coletores", "Número da Coleta", "Data da Coleta", "Localidade",
                               "Elevação", "Observação"])
i = 1
for line in range(lines):
    url = url_information[line]
    response = requests.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    input_element = soup.find('input', {'name': 'dadosTestemunhoJSON'})

    json_string = input_element['value']
    json_data = json.loads(json_string)

    scientific_name = json_data.get("nomeCompletoDeterminacao", "")
    scientific_name = scientific_name.replace('<i>', "").replace('</i>', "")
    insert(new_df, line, "Nome Científico", scientific_name)

    insert(new_df, line, "Código de Barra", json_data.get("codigoBarra", ""))
    insert(new_df, line, "idTestemunho", json_data.get("idTestemunho", ""))
    insert(new_df, line, "Coletor Principal", json_data.get("coletorPrincipal", ""))
    insert(new_df, line, "Outros Coletores", json_data.get("outrosColetores", ""))
    insert(new_df, line, "Número da Coleta", json_data.get("numeroColeta", ""))
    insert(new_df, line, "Data da Coleta", json_data.get("dataColeta", ""))
    insert(new_df, line, "Localidade", json_data.get("localColeta", ""))
    insert(new_df, line, "Elevação", json_data.get("elevacao", ""))
    insert(new_df, line, "Observação", json_data.get("observacao", ""))

    print(f"página: {i} de {lines}")
    i += 1

new_df.to_excel('output-information.xlsx', index=False)
