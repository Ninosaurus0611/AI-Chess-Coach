from flask import Flask, request, render_template
import chess.pgn
import io
import subprocess

app = Flask(__name__)

STOCKFISH_PATH = "C:\Users\ninod\OneDrive\Dingen Nino\Projecten\AI Chess Coach\stockfish.exe"

def