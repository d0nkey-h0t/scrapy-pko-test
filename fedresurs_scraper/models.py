from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, func, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import UniqueConstraint

Base = declarative_base()

class BankruptcyRecord(Base):
    __tablename__ = 'bankruptcy_records'
    id = Column(Integer, primary_key=True, autoincrement=True)
    inn = Column(String(20), nullable=False)
    case_number = Column(Text)
    publish_date = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        UniqueConstraint('inn', name='ux_inn'),
    )

class BankruptcyDocRecord(Base):
    __tablename__ = 'bankruptcy_docs'
    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(Integer, ForeignKey('bankruptcy_records.id'), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now())
