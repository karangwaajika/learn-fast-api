from sqlmodel import Field, SQLModel

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True) # none tell to let DB generate id, primary true= automatic
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(unique=True, index=True)
    address: str = Field(min_length=1, max_length=100)