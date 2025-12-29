from typing import List
from typing import Optional
from sqlalchemy import ForeignKey, String, create_engine, select, insert
from sqlalchemy.orm import DeclarativeBase, Mapped, Session
from sqlalchemy.orm import mapped_column, relationship


class Base(DeclarativeBase):
    pass

engine = create_engine("sqlite:///studying.db", echo=True)


class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    fullname: Mapped[Optional[str]]

    addresses: Mapped[List["Address"]] = relationship(
        back_populates='user', cascade="all, delete-orphan"
    )

    def __repr__(self) ->str:
        return (f"User(id={self.id!r}, name={self.name!r},"
                f"fullname={self.fullname!r})")

class Address(Base):
    __tablename__ = "address"

    id: Mapped[int] = mapped_column(primary_key=True)
    email_address: Mapped[str]
    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))

    user: Mapped["User"] = relationship(back_populates='addresses')
    def __repr__(self) -> str:
        return f"Address(id={self.id!r}, email_address={self.email_address!r})"

# Base.metadata.create_all(engine) для создание файла

#session

with Session(engine) as session:
    spongebob = User(
        name = "spongebob",
        fullname = "spongebob squarepants",
        addresses = [Address(email_address="spongebob@sqlalchemy.org")],
    )
    sandy = User(
        name="sandy",
        fullname="Sandy Cheeks",
        addresses=[
            Address(email_address="sandy@sqlalchemy.org"),
            Address(email_address="sandy@squirrelpower.org"),
        ],
    )
    patric = User(
        name="patric",
        fullname="Patric Star",
    )

    # session.add_all([spongebob, sandy, patric])
    #
    # session.commit()

#SELECT

session = Session(engine)

stmt  =select(User).where(User.name == "patric")

patric = session.scalars(stmt).first()
patric.addresses.append(Address(email_address="patricBateman@sqlalchemy.org"))
session.commit()

stmt = select(User).where(User.fullname.in_(['spongebob squarepants', 'Patric Star']))

for u in session.scalars(stmt):
    print(u)

stmt = select(Address).where(Address.email_address.in_(['patricBateman@sqlalchemy.org']))

for a in session.scalars(stmt):
    print(a)