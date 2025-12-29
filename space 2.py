from typing import List, Optional
from sqlalchemy import ForeignKey, String, create_engine, select, insert, Date
from sqlalchemy.orm import DeclarativeBase, Mapped, Session
from sqlalchemy.orm import mapped_column, relationship, selectinload
from datetime import date


class Base(DeclarativeBase):
    pass

engine = create_engine("sqlite:///work tracker.db", echo = True)

class User(Base):
    __tablename__ = "user_account"
    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(unique=True, index=True)
    name: Mapped[str] = mapped_column(String(30))

    work_times: Mapped[List["Work_time"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (f"User(id={self.id!r}, tg_id={self.tg_id!r},"
                f"name={self.name!r})")

    def to_report(self) -> str:
        lines = [f"User(id={self.id}, name={self.name})"]
        sum_hour = 0
        for wt in self.work_times:
            lines.append(f"|{wt.date} - {wt.hour} часов")
            sum_hour += wt.hour

        lines.append(f"= в сумме: {sum_hour} часов")
        return "\n".join(lines)

class Work_time(Base):
    __tablename__ = "work_time"

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[str] = mapped_column(String(10))
    hour: Mapped[float]

    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    user: Mapped["User"] = relationship(back_populates="work_times")

    def __repr__(self) -> str:
        return (
            f"Work_time(id={self.id!r}, date={self.date!r}, hour={self.hour!r}, "
            f"user_id={self.user_id!r})"
        )

Base.metadata.create_all(engine)

def choosen_one(session: Session, username: str) -> None:
    stmt = (
        select(User)
        .where(User.name == username)
        .options(selectinload(User.work_times))
    )

    user = session.scalars(stmt).first()

    if user is None:
        print(f"Пользователь {username} не найден!")

    print(user.to_report())

with Session(engine) as session:
    sb1 = User(
        name = "sb1",
        tg_id = 11222,
    )
    sb2 = User(
        name = "sb2",
        tg_id = 223344,
    )

    # session.add_all([sb1, sb2])
    # session.flush()

    stmt = insert(Work_time).values([
        {"date": "2025-12-21", "hour": 8, "user_id": sb1.id},
        {"date": "2025-12-23", "hour": 6, "user_id": sb1.id},
        {"date": "2025-12-24", "hour": 8, "user_id": sb1.id},
        {"date": "2025-12-25", "hour": 9, "user_id": sb1.id},
        {"date": "2025-12-20", "hour": 10, "user_id": sb2.id},
        {"date": "2025-12-22", "hour": 8, "user_id": sb2.id},
        {"date": "2025-12-25", "hour": 5, "user_id": sb2.id},
        {"date": "2025-12-29", "hour": 8, "user_id": sb2.id},
    ])

    # session.execute(stmt)
    # session.commit()
with Session(engine) as session:
    stmt = (
        select(User)
        .options(selectinload(User.work_times))
        .order_by(User.id)
    )

    for user in session.scalars(stmt):
        if user.name == 'sb1':
            print(f"\nUser: id={user.id}, name = {user.name}")
            for wt in user.work_times:
                print(wt)

    choosen_one(session, "sb1")
