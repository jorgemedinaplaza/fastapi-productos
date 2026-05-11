from fastapi import FastAPI
import strawberry
from strawberry.fastapi import GraphQLRouter
from typing import List, Optional
from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# -----------------------------
# BASE DE DATOS (ORM)
# -----------------------------
DATABASE_URL = "sqlite:///./productos.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Modelo ORM
class ProductoModel(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    descripcion = Column(String)
    precio = Column(Float)

# Crear tablas
Base.metadata.create_all(bind=engine)

# -----------------------------
# SCHEMA GRAPHQL
# -----------------------------
@strawberry.type
class Producto:
    id: int
    nombre: str
    descripcion: str
    precio: float

# -----------------------------
# QUERIES (READ)
# -----------------------------
@strawberry.type
class Query:

    @strawberry.field
    def productos(self) -> List[Producto]:
        db = SessionLocal()
        productos = db.query(ProductoModel).all()
        db.close()
        return productos

    @strawberry.field
    def producto(self, id: int) -> Optional[Producto]:
        db = SessionLocal()
        producto = db.query(ProductoModel).filter(ProductoModel.id == id).first()
        db.close()
        return producto

# -----------------------------
# MUTATIONS (CRUD)
# -----------------------------
@strawberry.type
class Mutation:

    @strawberry.mutation
    def crear_producto(self, nombre: str, descripcion: str, precio: float) -> Producto:
        db = SessionLocal()
        nuevo = ProductoModel(nombre=nombre, descripcion=descripcion, precio=precio)
        db.add(nuevo)
        db.commit()
        db.refresh(nuevo)
        db.close()
        return nuevo

    @strawberry.mutation
    def actualizar_producto(self, id: int, nombre: str, descripcion: str, precio: float) -> Optional[Producto]:
        db = SessionLocal()
        producto = db.query(ProductoModel).filter(ProductoModel.id == id).first()

        if producto:
            producto.nombre = nombre
            producto.descripcion = descripcion
            producto.precio = precio
            db.commit()
            db.refresh(producto)

        db.close()
        return producto

    @strawberry.mutation
    def eliminar_producto(self, id: int) -> bool:
        db = SessionLocal()
        producto = db.query(ProductoModel).filter(ProductoModel.id == id).first()

        if producto:
            db.delete(producto)
            db.commit()
            db.close()
            return True

        db.close()
        return False

# -----------------------------
# APP FASTAPI
# -----------------------------
schema = strawberry.Schema(query=Query, mutation=Mutation)

app = FastAPI(title="API GraphQL CRUD Productos")

graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")

@app.get("/")
def root():
    return {"mensaje": "API funcionando correctamente"}