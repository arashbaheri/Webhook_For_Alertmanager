#!/usr/bin/python3
# Released under GPLv3+ Licence
# Arash Baheri<arashbaheri@icloud.com>, 2022
from flask import Flask, request, jsonify
import requests
from kavenegar import APIException, HTTPException, KavenegarAPI

app = Flask(__name__)

# Set to 'kavenegar' or 'farazsms'
sms_provider = 'kavenegar'


@app.route('/', methods=['POST'])
def main():
    payload = request.get_json(force=True)
    response = payload['alerts'][0]['annotations']['summary']
    status = payload['status']
    severity = payload['alerts'][0]['labels']['severity']
    massage = f"{severity}-{status} : \n{response}"
    decide_to_send(severity, massage)
    return jsonify(payload)


def decide_to_send(severity, massage):
    if severity == 'warning':
        return telegram(massage)
    elif severity == 'critical':
        telegram(massage)
        return sms(massage)


def telegram(massage):
    token = 'YOUR TELEGRAM BOT API TOKEN'
    chat_id = 'YOUR TELEGRAM CHAT ID'
    url = 'https://api.telegram.org'
    return requests.get(
        f'{url}/bot{token}/sendmessage?chat_id={chat_id}&text={massage}'
    )


def sms(massage):
    if sms_provider == 'farazsms':
        return farazsms(massage)
    return kavenegar_sms(massage)


def kavenegar_sms(massage):
    api_key = 'YOUR KAVENEGAR API KEY'
    sender = 'YOUR KAVENEGAR SENDER'
    receptor = 'YOUR NUMBER'
    try:
        api = KavenegarAPI(api_key)
        params = {
            'sender': sender,
            'receptor': receptor,
            'message': massage,
        }
        return api.sms_send(params)

    except APIException as e:
        print(e)
    except HTTPException as e:
        print(e)


def farazsms(massage):
    api_key = 'YOUR FARAZ SMS API KEY'
    line_number = 'YOUR FARAZ SMS LINE NUMBER'
    receptor = 'YOUR NUMBER'
    url = 'https://api.farazsms.com/ws/v1/sms/simple'
    headers = {
        'Api-Key': api_key,
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    }
    payload = {
        'text': massage,
        'recipients': [receptor],
        'line_number': line_number,
        'number_format': 'english',
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()

    except requests.exceptions.HTTPError as e:
        print(e)
    except requests.exceptions.RequestException as e:
        print(e)


if __name__ == "__main__":
    app.run(host='localhost', port=4560)
