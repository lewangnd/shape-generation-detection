import sys
import re
from PyQt5.QtWidgets import *

import filters
from generation import generate_video
from detection import detect_figures


class App(QMainWindow):

    def __init__(self):
        super().__init__()
        self.title = 'Projet vision'
        self.left = 0
        self.top = 0
        self.width = 700
        self.height = 300
        self.setWindowTitle(self.title)
        self.setGeometry(self.left, self.top, self.width, self.height)

        self.table_widget = MyTableWidget(self)
        self.setCentralWidget(self.table_widget)

        self.show()


class MyTableWidget(QWidget):
    def __init__(self, parent):
        super(QWidget, self).__init__(parent)
        self.layout = QVBoxLayout(self)
        self.fileName = ""
        self.video_path = ""
        self.video_save_path = ""

        # Initialize tab screen
        self.tabs = QTabWidget()
        self.tab1 = QWidget()
        self.tab2 = QWidget()
        self.tab3 = QWidget()
        self.tabs.resize(300, 200)

        # Add tabs
        self.tabs.addTab(self.tab1, "Partie 1")
        self.tabs.addTab(self.tab2, "Partie 2")
        self.tabs.addTab(self.tab3, "Partie 3")

        # adding elements
        # Label 1
        self.label1 = QLabel(self)
        self.label1.setText('Lien vers l\'image : ')

        # file name
        self.myTextBox = QTextEdit(self)
        self.myTextBox.setReadOnly(True)

        # Button 1 to get file path
        self.button1 = QPushButton(self)
        self.button1.setText('Choisir image')
        self.button1.clicked.connect(self.getfile)

        # Label 2
        self.label2 = QLabel(self)
        self.label2.setText('Filtre : ')

        # Combo box filter names
        self.cb = QComboBox(self)
        filter_names = ["Moyen", 'Médian',
                        'Gaussien', 'Laplacien', 'Morphologique']
        for name in filter_names:
            self.cb.addItem(name)

        self.label7 = QLabel(self)
        self.label7.setText('Taille filtre médian :')

        # nombre de forme
        self.kernal_size = QLineEdit(self)
        self.kernal_size.setText("5")

        # Button 2 to run filter
        self.button2 = QPushButton(self)
        self.button2.setText('Filtrer')
        self.button2.clicked.connect(self.filter)

        # Label 4
        self.label4 = QLabel(self)
        self.label4.setText('Nombre de formes :')
        self.label4.move(100, 170)
        self.label4.resize(120, 30)

        # nombre de forme
        self.nb_formes = QLineEdit(self)
        self.nb_formes.setText("5")
        self.nb_formes.move(300, 170)

        # Label 5
        self.label5 = QLabel(self)
        self.label5.setText('Min plage de couleurs (R,G,B) :')
        self.label5.move(100, 200)
        self.label5.resize(350, 30)

        # plage de couleurs
        self.p1 = QLineEdit(self)
        self.p1.setText("0,0,0")
        self.p1.move(300, 200)

        # Label 5
        self.label8 = QLabel(self)
        self.label8.setText('Max plage de couleurs (R,G,B) :')
        self.label8.move(100, 230)
        self.label8.resize(350, 30)

        self.p2 = QLineEdit(self)
        self.p2.setText("255,255,255")
        self.p2.move(300, 230)

        # Label 6
        self.label6 = QLabel(self)
        self.label6.setText('Délai de bruit en seconde :')
        self.label6.move(100, 260)

        # delai de bruit
        self.bruit = QLineEdit(self)
        self.bruit.setText("1")
        self.bruit.move(300, 260)

        # Label 9
        self.label9 = QLabel(self)
        self.label9.setText('Taille max de points de bruit (entre 1 et 10) :')
        self.label9.move(100, 260)

        # delai de bruit
        self.taille = QLineEdit(self)
        self.taille.setText("3")
        self.taille.move(300, 260)

        # Label 6
        self.label10 = QLabel(self)
        self.label10.setText('Nombre de points de bruit :')
        self.label10.move(100, 260)

        # delai de bruit
        self.nb_points = QLineEdit(self)
        self.nb_points.setText("10")
        self.nb_points.move(300, 260)

        # Label 1
        self.label11 = QLabel(self)
        self.label11.setText('Dossier de l\'enregistrement de la video : ')

        # file name
        self.lien_save_vid = QTextEdit(self)
        self.lien_save_vid.setReadOnly(True)

        # Button 1 to get file path
        self.button5 = QPushButton(self)
        self.button5.setText('Choisir dossier')
        self.button5.clicked.connect(self.getvideo_save_path)

        # bouton de generation de video
        self.button3 = QPushButton(self)
        self.button3.move(70, 300)
        self.button3.setText('Générer')
        self.button3.clicked.connect(self.generer)
        self.button3.resize(150, 30)

        # Label 1
        self.label12 = QLabel(self)
        self.label12.setText('Emplacement de la video : ')

        # file name
        self.lien = QTextEdit(self)
        self.lien.setReadOnly(True)

        # Button 1 to get file path
        self.button6 = QPushButton(self)
        self.button6.setText('Choisir vidéo')
        self.button6.clicked.connect(self.getvideo_path)

        # bouton de generation de video et detection de formes
        self.button4 = QPushButton(self)
        self.button4.move(270, 300)
        self.button4.setText('Détecter')
        self.button4.clicked.connect(self.detecter)
        self.button4.resize(150, 30)

        # Create first tab
        self.tab1.layout = QVBoxLayout()
        self.tab1.layout.addWidget(self.label1)
        self.tab1.layout.addWidget(self.myTextBox)
        self.tab1.layout.addWidget(self.button1)
        self.tab1.layout.addWidget(self.label2)
        self.tab1.layout.addWidget(self.cb)
        self.tab1.layout.addWidget(self.label7)
        self.tab1.layout.addWidget(self.kernal_size)
        self.tab1.layout.addWidget(self.button2)
        self.tab1.setLayout(self.tab1.layout)

        # Create second tab
        self.tab2.layout = QVBoxLayout()
        self.tab2.layout.addWidget(self.label4)
        self.tab2.layout.addWidget(self.nb_formes)
        self.tab2.layout.addWidget(self.label5)
        self.tab2.layout.addWidget(self.p1)
        self.tab2.layout.addWidget(self.label8)
        self.tab2.layout.addWidget(self.p2)
        self.tab2.layout.addWidget(self.label6)
        self.tab2.layout.addWidget(self.bruit)
        self.tab2.layout.addWidget(self.label9)
        self.tab2.layout.addWidget(self.taille)
        self.tab2.layout.addWidget(self.label10)
        self.tab2.layout.addWidget(self.nb_points)
        self.tab2.layout.addWidget(self.label11)
        self.tab2.layout.addWidget(self.lien_save_vid)
        self.tab2.layout.addWidget(self.button5)
        self.tab2.layout.addWidget(self.button3)
        self.tab2.setLayout(self.tab2.layout)

        self.tab3.layout = QVBoxLayout()
        self.tab3.layout.addWidget(self.label12)
        self.tab3.layout.addWidget(self.lien)
        self.tab3.layout.addWidget(self.button6)
        self.tab3.layout.addWidget(self.button4)
        self.tab3.setLayout(self.tab3.layout)

        # Add tabs to widget
        self.layout.addWidget(self.tabs)
        self.setLayout(self.layout)

    def getfile(self):
        self.fileName = QFileDialog.getOpenFileName(self, 'OpenFile')[0]
        self.myTextBox.setText(self.fileName)

    def getvideo_save_path(self):
        self.video_save_path = QFileDialog.getExistingDirectory(
            None, 'Select a folder:', './', QFileDialog.ShowDirsOnly)
        self.lien_save_vid.setText(self.video_save_path)

    def getvideo_path(self):
        self.video_path = QFileDialog.getOpenFileName(self, 'OpenFile')[0]
        self.lien.setText(self.video_path)

    def filter(self):
        if self.fileName == "":
            alert = QMessageBox()
            # execption si champs vide.
            alert.setText('Champs lien vers l\'image est vide ...')
            alert.exec_()
            return
        print("Applying filter : ", self.cb.currentText(),
              " To image in ", self.fileName)
        # the path is the variable self.fileName
        if self.cb.currentText() == "Médian":
            try:
                filters.median_filter(
                    self.fileName, kernel_size=int(self.kernal_size.text()))
            except Exception as e:
                alert = QMessageBox()
                # execption si champs vide.
                alert.setText('Champs taille filtre médian vide')
                alert.exec_()
                return

        elif self.cb.currentText() == "Moyen":
            filters.averaging_filter(self.fileName)
        elif self.cb.currentText() == "Gaussien":
            filters.gaussian_filter(self.fileName)
        elif self.cb.currentText() == "Laplacien":
            filters.laplacian_filter(self.fileName)
        elif self.cb.currentText() == "Morphologique":
            filters.mophologic_filter(self.fileName)

    def generer(self):
        print("generation de video")
        alert = QMessageBox()
        if self.video_save_path == "":
            alert = QMessageBox()
            # execption si champs vide.
            alert.setText(
                'Champs emplacement d\'enregistrement de video est vide ...')
            alert.exec_()
            return
        try:
            nb_forme = int(self.nb_formes.text())
            l = re.findall(r'\d+', self.p1.text())
            h, s, v = int(l[0]), int(l[1]), int(l[2])
            if h > 255 or s > 255 or v > 255 or h < 0 or s < 0 or v < 0:
                # execption si champs vide.
                alert.setText('plage de couleur fausse')
                alert.exec_()
                return
            plage_min = (h, s, v)
            l = re.findall(r'\d+', self.p2.text())
            h, s, v = int(l[0]), int(l[1]), int(l[2])
            if h > 255 or s > 255 or v > 255 or h < 0 or s < 0 or v < 0:
                # execption si champs vide.
                alert.setText('plage de couleur fausse')
                alert.exec_()
                return
            plage_max = (h, s, v)
            delai_bruit = int(self.bruit.text())
            taille = int(self.taille.text())
            nb_points = int(self.nb_points.text())
            if taille < 1 or taille > 10:
                alert.setText('plage de taille max fausse')
                alert.exec_()
                return
            print("Nombre de formes : ", nb_forme)
            print("Plage min : ", plage_min)
            print("Plage max : ", plage_max)
            print("Délai de bruit : ", delai_bruit)
            # taille, nb_points, self.video_save_path
            generate_video(self.video_save_path,
                           nb_forme, plage_min, plage_max, nb_points, taille, delai_bruit)
        except Exception as e:
            print(e)
            # execption si champs vide.
            alert.setText('Champs requis vide ...')
            alert.exec_()

    def detecter(self):
        print("detection de formes")
        print("generation de video")
        alert = QMessageBox()
        if self.video_path == "":
            alert = QMessageBox()
            # execption si champs vide.
            alert.setText(
                'Champs emplacement d\'enregistrement de video est vide ...')
            alert.exec_()
            return
        try:
            # self.video_path
            # frames = generation.generate_video(
            #    nb_forme, plage_min, plage_max, nb_points, taille, delai_bruit)
            # detection.detect_figures(frames)
            print(self.video_path)
            detect_figures(self.video_path)
        except Exception as e:
            print(e)
            # execption si champs vide.
            alert.setText('Champs requis vide ...')
            alert.exec_()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = App()
    sys.exit(app.exec_())
