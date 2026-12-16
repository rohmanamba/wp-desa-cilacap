import { SNSClient, PublishCommand } from '@aws-sdk/client-sns';

const sns = new SNSClient({});

export const handler = async (event) => {
  for (const r of event.Records) {
    const t = JSON.parse(r.body);
    await sns.send(new PublishCommand({
      TopicArn: process.env.TOPIC_ARN,
      Subject: `Buku tamu baru dari ${t.nama}`.slice(0, 100),
      Message: `${t.nama} menulis:\n${t.pesan}`,
    }));
  }
};
