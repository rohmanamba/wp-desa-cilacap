import json, os, time, uuid, boto3

db = boto3.resource('dynamodb').Table(os.environ['TABLE'])
sqs = boto3.client('sqs')
H = {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}

def resp(code, body):
    return {'statusCode': code, 'headers': H, 'body': json.dumps(body, default=str)}

def handler(event, _ctx):
    if event['httpMethod'] == 'GET':
        items = db.scan(Limit=50)['Items']
        items.sort(key=lambda i: i['waktu'], reverse=True)
        return resp(200, items)
    try:
        d = json.loads(event.get('body') or '{}')
        nama, pesan = d['nama'].strip(), d['pesan'].strip()
    except (ValueError, KeyError, AttributeError):
        return resp(400, {'error': 'nama dan pesan wajib diisi'})
    if not nama or not pesan or len(pesan) > 500:
        return resp(400, {'error': 'data tidak valid'})
    item = {'id': str(uuid.uuid4()), 'nama': nama, 'pesan': pesan, 'waktu': int(time.time())}
    db.put_item(Item=item)
    sqs.send_message(QueueUrl=os.environ['QUEUE_URL'], MessageBody=json.dumps(item))
    return resp(201, item)
