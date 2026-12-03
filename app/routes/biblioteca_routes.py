from flask import Blueprint, flash, redirect, render_template, request, url_for
from app.models import Libro, db
biblioteca_bp = Blueprint('biblioteca', __name__)

@biblioteca_bp.route('/biblioteca')
def biblioteca():
    libros = Libro.query.all()
    total_titulos = len(libros)
    total_copias = sum(libro.cantidad_copias for libro in libros)

    datos_stats = {
        'total_titulos': total_titulos, 
        'total_ejemplares': total_copias, 
        'copias_disponibles': total_copias, 
        'prestamos_activos': 0, 
        'lectores_activos': 0,
    }
    
    return render_template(
        'biblioteca.html',
        stats=datos_stats,
        libros=[],
        prestamos=[]
    )


@biblioteca_bp.route('/biblioteca/libros', methods=['POST'])
def agregar_libro():
    titulo = (request.form.get('titulo') or '').strip()
    subtitulo = (request.form.get('subtitulo') or '').strip()
    autor = (request.form.get('autor') or '').strip()
    genero = (request.form.get('genero') or '').strip()
    idioma = (request.form.get('idioma') or '').strip()
    isbn = (request.form.get('isbn') or '').strip()
    subtitulo = subtitulo or None
    genero = genero or None
    idioma = idioma or None
    isbn = isbn or None

    paginas = (request.form.get('cantidad_paginas') or '').strip()
    copias = (request.form.get('cantidad_copias') or '').strip()

    try:
        cantidad_paginas = int(paginas) if paginas else None
        cantidad_copias = int(copias) if copias else 0
    except ValueError:
        flash('La cantidad de páginas y copias deben ser enteros.', 'danger')
        return redirect(url_for('biblioteca.biblioteca'))



    if not titulo or not autor:
        flash('El título y el autor son obligatorios.', 'danger')
        return redirect(url_for('biblioteca.biblioteca'))


    if cantidad_paginas is not None and cantidad_paginas <= 0:
        flash('La cantidad de páginas debe ser mayor a 0.', 'danger')
        return redirect(url_for('biblioteca.biblioteca'))


    if cantidad_copias < 0:
        flash('La cantidad de copias no puede ser negativa.', 'danger')
        return redirect(url_for('biblioteca.biblioteca')) 


    if isbn is not None:
        if len(isbn) > 13:
            flash('El ISBN no puede contener más de 13 caracteres.', 'danger')
            return redirect(url_for('biblioteca.biblioteca'))
        libro_existente = Libro.query.filter_by(isbn=isbn).first()
        if libro_existente:
            flash('Ya existe un libro registrado con ese ISBN.', 'danger')
            return redirect(url_for('biblioteca.biblioteca'))
 
    



    nuevo_libro = Libro(
       titulo=titulo,
       subtitulo=subtitulo,
       autor=autor,
       genero=genero,
       idioma=idioma,
       cantidad_paginas=cantidad_paginas,
       isbn=isbn,
       cantidad_copias=cantidad_copias,
    )
    try:
        db.session.add(nuevo_libro)
        db.session.commit()
        flash('Libro se agregó correctamente', 'success')
    except Exception:
        db.session.rollback()
        flash('Ocurrió un error al cargar el libro, intente nuevamente.', 'danger')

    return redirect(url_for('biblioteca.biblioteca'))