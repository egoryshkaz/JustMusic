import tkinter as tk
from tkinter import filedialog, Listbox, Scrollbar, messagebox
import os
import pygame
import shutil
from pygame import mixer

class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("SoundCloud-like Player")
        self.root.geometry("800x500")
        self.root.resizable(False, False)
        
        self.music_folder = ""
        self.song_list = []
        self.current_track = 0
        self.playing = False
        self.paused = False
        
        pygame.mixer.init()
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        
        self.create_widgets()
        
        if not os.path.exists("Music"):
            os.makedirs("Music")
        
        # Автоматически загружаем музыку из папки Music при запуске
        if os.path.exists("Music") and os.listdir("Music"):
            self.music_folder = "Music"
            self.update_playlist()
        
    def create_widgets(self):
        top_frame = tk.Frame(self.root, bg="#2c3e50", height=50)
        top_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        top_frame.columnconfigure(1, weight=1)
        
        browse_btn = tk.Button(top_frame, text="Обзор", command=self.browse_folder, 
                              bg="#3498db", fg="white", width=10)
        browse_btn.grid(row=0, column=0, padx=(0, 10))
        
        self.search_entry = tk.Entry(top_frame, font=("Arial", 10))
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.search_entry.bind("<Return>", lambda event: self.search_music())
        
        search_btn = tk.Button(top_frame, text="Поиск", command=self.search_music,
                              bg="#3498db", fg="white", width=10)
        search_btn.grid(row=0, column=2)
        
        main_frame = tk.Frame(self.root)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        listbox_frame = tk.Frame(main_frame)
        listbox_frame.grid(row=0, column=0, sticky="nsew")
        listbox_frame.columnconfigure(0, weight=1)
        listbox_frame.rowconfigure(0, weight=1)
        
        scrollbar = Scrollbar(listbox_frame)
        scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.playlist = Listbox(listbox_frame, yscrollcommand=scrollbar.set, 
                               font=("Arial", 11), selectmode=tk.SINGLE)
        self.playlist.grid(row=0, column=0, sticky="nsew")
        self.playlist.bind('<<ListboxSelect>>', self.select_track)
        scrollbar.config(command=self.playlist.yview)
        
        control_frame = tk.Frame(self.root, height=80)
        control_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        self.prev_btn = tk.Button(control_frame, text="⏮", font=("Arial", 20), 
                            width=3, command=self.prev_track)
        self.prev_btn.grid(row=0, column=0, padx=(0, 20))
        
        self.play_btn = tk.Button(control_frame, text="▶", font=("Arial", 20), 
                            width=3, command=self.play_pause)
        self.play_btn.grid(row=0, column=1)
        
        self.next_btn = tk.Button(control_frame, text="⏭", font=("Arial", 20), 
                            width=3, command=self.next_track)
        self.next_btn.grid(row=0, column=2, padx=(20, 0))
        
        control_frame.grid_columnconfigure(0, weight=1)
        control_frame.grid_columnconfigure(3, weight=1)
        
        # Добавляем информацию о текущем треке
        self.current_track_label = tk.Label(self.root, text="Трек не выбран", font=("Arial", 10))
        self.current_track_label.grid(row=3, column=0, sticky="w", padx=10, pady=(0, 5))
        
    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.music_folder = folder_selected
            self.update_playlist()
            
    def update_playlist(self):
        self.playlist.delete(0, tk.END)
        self.song_list = []
        
        audio_extensions = ('.WMP11.AssocFile.MP3','.mp3', '.wav', '.ogg', '.flac', '.m4a', '.wma')
        
        if not self.music_folder:
            return
            
        for root, dirs, files in os.walk(self.music_folder):
            for file in files:
                if file.lower().endswith(audio_extensions):
                    full_path = os.path.join(root, file)
                    self.song_list.append(full_path)
                    self.playlist.insert(tk.END, os.path.basename(full_path))
        
        if self.song_list:
            self.current_track_label.config(text=f"Найдено треков: {len(self.song_list)}")
        else:
            self.current_track_label.config(text="Треки не найдены")
    
    def search_music(self):
        query = self.search_entry.get().lower()
        if not query:
            messagebox.showinfo("Информация", "Введите запрос для поиска")
            return
            
        found_files = []
        audio_extensions = ('.WMP11.AssocFile.MP3','.mp3', '.wav', '.ogg', '.flac', '.m4a', '.wma')
        
        # Ищем в стандартных папках с музыкой
        music_folders = [
            os.path.expanduser("~/Music"),
            os.path.expanduser("~/Музыка"),
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Загрузки")
        ]
        
        for folder in music_folders:
            if os.path.exists(folder):
                for root, dirs, files in os.walk(folder):
                    for file in files:
                        if query in file.lower() and file.lower().endswith(audio_extensions):
                            full_path = os.path.join(root, file)
                            found_files.append(full_path)
        
        if not found_files:
            messagebox.showinfo("Результат", "Файлы не найдены")
            return
            
        for file_path in found_files:
            dest_path = os.path.join("Music", os.path.basename(file_path))
            if not os.path.exists(dest_path):
                try:
                    shutil.copy2(file_path, dest_path)
                except Exception as e:
                    print(f"Ошибка копирования файла: {e}")
        
        self.music_folder = "Music"
        self.update_playlist()
        messagebox.showinfo("Результат", f"Найдено и скопировано {len(found_files)} файлов")
    
    def select_track(self, event):
        if self.playlist.curselection():
            self.current_track = self.playlist.curselection()[0]
            self.play_music()
    
    def play_music(self):
        if self.song_list and self.current_track < len(self.song_list):
            try:
                pygame.mixer.music.load(self.song_list[self.current_track])
                pygame.mixer.music.play()
                self.playing = True
                self.paused = False
                self.play_btn.config(text="⏸")
                self.current_track_label.config(text=f"Сейчас играет: {os.path.basename(self.song_list[self.current_track])}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось воспроизвести файл: {e}")
    
    def play_pause(self):
        if not self.song_list:
            messagebox.showinfo("Информация", "Нет треков для воспроизведения")
            return
            
        if self.playing:
            if self.paused:
                pygame.mixer.music.unpause()
                self.paused = False
                self.play_btn.config(text="⏸")
            else:
                pygame.mixer.music.pause()
                self.paused = True
                self.play_btn.config(text="▶")
        else:
            self.current_track = 0
            self.play_music()
    
    def prev_track(self):
        if self.song_list:
            self.current_track = (self.current_track - 1) % len(self.song_list)
            self.playlist.select_clear(0, tk.END)
            self.playlist.select_set(self.current_track)
            self.play_music()
    
    def next_track(self):
        if self.song_list:
            self.current_track = (self.current_track + 1) % len(self.song_list)
            self.playlist.select_clear(0, tk.END)
            self.playlist.select_set(self.current_track)
            self.play_music()

if __name__ == "__main__":
    root = tk.Tk()
    app = MusicPlayer(root)
    root.mainloop()