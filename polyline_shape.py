from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor, QPainterPath, QPainterPathStroker, QPen
from PyQt6.QtWidgets import QGraphicsPathItem
from shape_model import ShapeModel


class PolylineItem(QGraphicsPathItem):
    """
    Графический объект ломаной с выделением по контуру в открытом состоянии

    :ivar closed: замкнута ли ломаная
    :ivar is_point: состоит ли ломаная из одной точки
    """

    def shape(self):
        """
        Возвращает область попадания мыши

        :return: контур открытой линии или область замкнутой фигуры
        """
        if self.closed or self.is_point:
            return super().shape()
        return QPainterPathStroker(self.pen()).createStroke(self.path())


class PolylineShape(ShapeModel):
    """
    Ломаная из точек

    :ivar points: список вершин QPointF
    :ivar closed: замкнута ли ломаная
    """

    def __init__(self, points, pen_color, pen_width, fill_color="none", closed=False):
        """
        Создаёт модель ломаной

        :param points: вершины ломаной
        :param pen_color: цвет контура
        :param pen_width: толщина контура
        :param fill_color: цвет заливки
        :param closed: признак замкнутого контура
        """
        super().__init__(0, 0, 0, 0, pen_color, fill_color, pen_width)
        self.points = list(points)
        self.closed = closed

    def draw(self, scene):
        """
        Добавляет ломаную на сцену

        :param scene: сцена QGraphicsScene
        """
        self.item = PolylineItem()
        self.update_path()
        scene.addItem(self.item)

    def update_path(self):
        """
        Обновляет контур после добавления вершины или замыкания
        """
        path = QPainterPath()
        pen = QPen(QColor(self.pen_color), self.pen_width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        self.item.is_point = len(self.points) == 1
        if self.item.is_point:
            radius = max(2, self.pen_width / 2)
            path.addEllipse(self.points[0], radius, radius)
            pen.setStyle(Qt.PenStyle.NoPen)
        else:
            path.moveTo(self.points[0])
            for point in self.points[1:]:
                path.lineTo(point)

        if self.closed:
            path.closeSubpath()

        self.item.closed = self.closed
        self.item.setPen(pen)
        self.item.setPath(path)
        if self.item.is_point:
            self.item.setBrush(QBrush(QColor(self.pen_color)))
        elif self.closed and self.fill_color != "none":
            self.item.setBrush(QBrush(QColor(self.fill_color)))
        else:
            self.item.setBrush(QBrush(Qt.BrushStyle.NoBrush))

        rect = self.item.sceneBoundingRect()
        self.x, self.y = rect.x(), rect.y()
        self.w, self.h = rect.width(), rect.height()

    def close(self):
        """
        Замыкает контур, если есть минимум три разные вершины

        :return: удалось ли замкнуть ломаную
        """
        if self.closed or len({(point.x(), point.y()) for point in self.points}) < 3:
            return False
        self.closed = True
        self.update_path()
        return True

    def to_text(self):
        """
        Превращает ломаную в строку для txt-файла

        :return: строка с вершинами, стилем и положением фигуры
        """
        points_data = ":".join(f"{point.x()},{point.y()}" for point in self.points)
        pos = self.item.pos()
        origin = self.item.transformOriginPoint()
        return (
            f"POLYLINE pen={self.pen_color} fill={self.fill_color} "
            f"width={self.pen_width} points={points_data} closed={int(self.closed)} "
            f"dx={pos.x()} dy={pos.y()} ox={origin.x()} oy={origin.y()} "
            f"rotation={self.rotation}"
        )
