import boto3
import psycopg2

# 1. Export PostgreSQL data to CSV
conn = psycopg2.connect("dbname=mydb user=<user> password=<pass> host=<host>")
cur = conn.cursor()
cur.copy_expert("COPY my_table TO STDOUT WITH CSV HEADER", open('/tmp/data.csv', 'w'))

# 2. Upload to S3
s3 = boto3.client('s3')
s3.upload_file('/tmp/data.csv', 'my-bucket', 'data/my_table.csv')

# 3. COPY into Redshift
redshift_data = boto3.client('redshift-data')
redshift_data.execute_statement(
    ClusterIdentifier='my-cluster',
    Database='mydb',
    DbUser='<user>',
    Sql=f"""
        COPY my_table FROM 's3://my-bucket/data/my_table.csv'
        IAM_ROLE 'arn:aws:iam::<account>:role/RedshiftS3Role'
        CSV IGNOREHEADER 1;
    """
)
