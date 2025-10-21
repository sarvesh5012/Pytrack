import os
from app import app, db, ChangeRequest
import pandas as pd
import matplotlib.pyplot as plt

output_dir = 'reports'
os.makedirs(output_dir, exist_ok=True)

with app.app_context():
    crs = ChangeRequest.query.all()
    data = [{'id':c.id, 'status':c.status, 'created_at':c.created_at} for c in crs]
    if not data:
        print('No CR data to visualize. Create some CRs first.')
    else:
        df = pd.DataFrame(data)
        df['created_at'] = pd.to_datetime(df['created_at'])
        # Plot counts by status
        status_counts = df['status'].value_counts()
        plt.figure(figsize=(6,4))
        status_counts.plot(kind='bar')
        plt.title('Change Requests by Status')
        plt.xlabel('Status')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir,'crs_by_status.png'))
        plt.close()
        # Time series of CRs created per day
        df['date'] = df['created_at'].dt.date
        daily = df.groupby('date').size()
        plt.figure(figsize=(6,4))
        daily.plot(kind='line', marker='o')
        plt.title('CRs over time')
        plt.xlabel('Date')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir,'crs_over_time.png'))
        plt.close()
        print('Reports generated in', output_dir)
