from sqlalchemy import Column, Integer, JSON, MetaData, String, Table, create_engine

metadata = MetaData()
trips = Table('trips', metadata,
              Column('id', String, primary_key=True), Column('input_json', JSON),
              Column('policy_version', String), Column('revision', Integer),
              Column('batch_state', String), Column('progress_json', JSON), Column('advice_json', JSON))
documents = Table('documents', metadata,
                  Column('id', String, primary_key=True), Column('task_id', String),
                  Column('original_name', String), Column('storage_key', String),
                  Column('processing_state', String), Column('error', String), Column('parsed_pages_json', JSON))
materials = Table('materials', metadata,
                  Column('document_id', String, primary_key=True), Column('raw_recognition_json', JSON),
                  Column('override_json', JSON), Column('assignment_confirmation_json', JSON))
packages = Table('packages', metadata,
                 Column('id', String, primary_key=True), Column('task_id', String),
                 Column('storage_key', String), Column('created_at', String))


def open_database(data_dir):
    data_dir.mkdir(parents=True, exist_ok=True)
    engine = create_engine('sqlite:///' + str(data_dir / 'demo.sqlite3'),
                           connect_args={'check_same_thread': False})
    metadata.create_all(engine)
    return engine
