"""
Tora SSH Module – Gestion de la connexion SSH et de la génération vidéo distante

Ce module gère :
- Connexion SSH via ProxyJump (bastion)
- Transfert SFTP des fichiers
- Lancement de la commande Tora sur la machine distante
- Suivi de la génération et récupération de la vidéo

"""

import os
import threading
import uuid
from pathlib import Path
from typing import Callable, Optional
from datetime import datetime

import paramiko
from paramiko.ssh_exception import SSHException, NoValidConnectionsError
from PySide6.QtCore import QTimer


class ToraSSHManager:
    """
    Gestionnaire SSH pour la génération vidéo distante via Tora.
    
    Utilise la configuration ProxyJump définie dans ~/.ssh/config.
    """

    def __init__(self, bastion_host: str, target_host: str, target_user: str):
        """
        Initialise le gestionnaire SSH.
        
        Args:
            bastion_host: Hôte bastion (e.g., "ssh.enst.fr")
            target_host: Hôte cible GPU (e.g., "137.194.176.64")
            target_user: Utilisateur sur l'hôte cible (e.g., "artishow_2026")
        """
        self.bastion_host = bastion_host
        self.target_host = target_host
        self.target_user = target_user
        
        self.bastion_client = None
        self.transport = None
        self.target_client = None
        
        self.job_id = str(uuid.uuid4())[:8]
        self.remote_dir = f"/tmp/tora_{self.job_id}"
        
    def connect(self) -> bool:
        """
        Établit la connexion SSH via ProxyJump en utilisant la config de ~/.ssh/config.
        Retourne True si succès, False sinon.
        """
        try:
            # Charger la config SSH
            ssh_config = paramiko.SSHConfig()
            ssh_config_path = Path.home() / ".ssh" / "config"
            
            if not ssh_config_path.exists():
                raise FileNotFoundError(f"Fichier SSH config non trouvé: {ssh_config_path}")
            
            with open(ssh_config_path) as f:
                ssh_config.parse(f)
            
            # Récupérer la config pour le bastion
            bastion_cfg = ssh_config.lookup(self.bastion_host)
            target_cfg = ssh_config.lookup(self.target_host)
            
            # Extraire les paramètres
            bastion_user = bastion_cfg.get("user", "dubus-25")
            target_user_cfg = target_cfg.get("user", self.target_user)
            bastion_hostname = bastion_cfg.get("hostname", self.bastion_host)
            target_hostname = target_cfg.get("hostname", self.target_host)
            
            # Chemin de la clé privée (utiliser la clé par défaut si elle existe)
            key_path = Path.home() / ".ssh" / "id_rsa"
            if not key_path.exists():
                raise FileNotFoundError(f"Clé SSH privée non trouvée: {key_path}")
            
            # Connexion au bastion
            self.bastion_client = paramiko.SSHClient()
            self.bastion_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            print(f"[SSH] Connexion au bastion: {bastion_user}@{bastion_hostname}")
            self.bastion_client.connect(
                hostname=bastion_hostname,
                username=bastion_user,
                key_filename=str(key_path),
                timeout=30
            )
            
            # Établir un tunnel SSH jusqu'à la machine cible via le bastion
            print(f"[SSH] Établissement du tunnel via bastion vers {target_user_cfg}@{target_hostname}")
            bastion_transport = self.bastion_client.get_transport()
            channel = bastion_transport.open_channel(
                "direct-tcpip",
                (target_hostname, 22),
                ("127.0.0.1", 0)
            )
            
            # Connexion à la machine distante via le tunnel en utilisant le channel
            # plutôt que Transport.connect + pkey (meilleure compatibilité avec différents formats de clés).
            self.target_client = paramiko.SSHClient()
            self.target_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            # Utiliser SSHClient.connect avec `sock=channel` et la clé existante
            try:
                self.target_client.connect(
                    hostname=target_hostname,
                    username=target_user_cfg,
                    key_filename=str(key_path),
                    sock=channel,
                    timeout=30,
                )
            except Exception:
                # Fallback : essayer sans key_filename (utiliser agent/forwarding)
                self.target_client.connect(hostname=target_hostname, username=target_user_cfg, sock=channel, timeout=30)
            
            print("[SSH] ✓ Connexion établie avec succès")
            return True
            
        except FileNotFoundError as e:
            print(f"[SSH] ✗ Erreur fichier: {e}")
            return False
        except (SSHException, NoValidConnectionsError, Exception) as e:
            print(f"[SSH] ✗ Erreur connexion: {e}")
            self._cleanup()
            return False
    
    def disconnect(self):
        """Ferme les connexions SSH."""
        self._cleanup()
    
    def _cleanup(self):
        """Nettoie les ressources SSH."""
        if self.target_client:
            self.target_client.close()
            self.target_client = None
        if self.bastion_client:
            self.bastion_client.close()
            self.bastion_client = None
        self.transport = None
    
    def upload_files(self, trajectory_file: Path, prompt: str) -> bool:
        """
        Envoie le fichier de trajectoire et crée un fichier prompt distant.
        
        Args:
            trajectory_file: Chemin local du fichier trajectoire
            prompt: Texte du prompt à utiliser
            
        Returns:
            True si succès
        """
        try:
            if not self.target_client:
                raise RuntimeError("Pas de connexion SSH établie")
            
            # Créer le répertoire de travail distant
            sftp = self.target_client.open_sftp()
            try:
                sftp.stat(self.remote_dir)
            except IOError:
                # Répertoire n'existe pas, le créer
                sftp.mkdir(self.remote_dir)
            
            # Envoyer le fichier trajectoire
            remote_trajectory = f"{self.remote_dir}/trajectory.txt"
            print(f"[SFTP] Envoi de {trajectory_file} vers {remote_trajectory}")
            sftp.put(str(trajectory_file), remote_trajectory)
            
            # Créer et envoyer le fichier prompt
            remote_prompt = f"{self.remote_dir}/prompt.txt"
            with sftp.file(remote_prompt, "w") as f:
                f.write(prompt)
            print(f"[SFTP] Création du fichier prompt distant: {remote_prompt}")
            
            sftp.close()
            print("[SFTP] ✓ Fichiers envoyés avec succès")
            return True
            
        except Exception as e:
            print(f"[SFTP] ✗ Erreur lors du transfert: {e}")
            return False
    
    def launch_generation(self, output_filename: str = "output.mp4") -> bool:
        """
        Lance la génération vidéo Tora sur la machine distante.
        
        Args:
            output_filename: Nom du fichier vidéo à générer
            
        Returns:
            True si la commande a pu être lancée
        """
        try:
            if not self.target_client:
                raise RuntimeError("Pas de connexion SSH établie")
            
            trajectory_file = f"{self.remote_dir}/trajectory.txt"
            prompt_file = f"{self.remote_dir}/prompt.txt"
            output_file = f"{self.remote_dir}/{output_filename}"

            # Construire la commande Tora.
            # conda n'est pas dans le PATH des sessions SSH non-interactives :
            # on doit sourcer explicitement le script d'init conda avant de
            # l'appeler. On cherche conda.sh aux emplacements standards.
            model_path = "../../Tora/diffusers-version/ckpts/Tora_T2V_diffusers"

            # Chemin conda spécifique à la machine GPU (hill / artishow_2026).
            # Trouvé via `conda info --base` → /data_slow/tora/miniconda
            CONDA_SH = "/data_slow/tora/miniconda/etc/profile.d/conda.sh"
            conda_init = (
                f'. {CONDA_SH} || {{ echo "ERROR: conda.sh not found at {CONDA_SH}"; exit 1; }}'
            )

            cmd = (
                f"{conda_init} && "
                f"cd ../../data_slow/tora/motiongen/our_diffusers_version && "
                f"conda run -n tora_diffusers --no-capture-output python inference.py "
                f'--prompt "$(cat {prompt_file})" '
                f"--model_path {model_path} "
                f"--output_path {output_file} "
                f"--generate_type t2v --point_path {trajectory_file} "
                f"--enable_model_cpu_offload --enable_slicing --enable_tiling"
            )

            # On passe la commande via un heredoc pour éviter tout problème
            # d'échappement de guillemets ($(cat ...) doit rester intact).
            remote_log = f"{self.remote_dir}/tora_run.log"
            bg_cmd = (
                f"nohup bash << 'TORA_EOF' > {remote_log} 2>&1 &\n"
                f"{cmd}\n"
                f"TORA_EOF\n"
                f"echo $!"
            )

            print(f"[SSH] Lancement de la génération (background): {bg_cmd}")
            stdin, stdout, stderr = self.target_client.exec_command(bg_cmd)
            pid = stdout.read().decode().strip()
            err = stderr.read().decode().strip()
            if err:
                print(f"[SSH] Erreur lors du lancement (stderr): {err}")
            if pid:
                try:
                    self.remote_pid = int(pid)
                except Exception:
                    self.remote_pid = None
                print(f"[SSH] Commande démarrée en arrière-plan, PID={pid}")
                return True
            else:
                print("[SSH] ✗ Impossible de récupérer le PID du processus distant")
                return False
            
        except Exception as e:
            print(f"[SSH] ✗ Erreur lors du lancement: {e}")
            return False
    
    def wait_and_download(
        self,
        local_output_dir: Path,
        output_filename: str = "output.mp4",
        on_progress: Optional[Callable[[str], None]] = None,
        timeout_seconds: int = 1800  # 30 min timeout
    ) -> Optional[Path]:
        """
        Attend la génération et télécharge la vidéo.
        
        Args:
            local_output_dir: Répertoire local où stocker la vidéo
            output_filename: Nom du fichier vidéo
            on_progress: Callback pour les mises à jour de progression
            timeout_seconds: Timeout en secondes (par défaut 30 min)
            
        Returns:
            Chemin local du fichier vidéo ou None en cas d'erreur
        """
        try:
            if not self.target_client:
                raise RuntimeError("Pas de connexion SSH établie")
            
            # Le fichier de sortie est écrit dans self.remote_dir (voir launch_generation)
            remote_output = f"{self.remote_dir}/{output_filename}"
            remote_log    = f"{self.remote_dir}/tora_run.log"  # noqa: F841  (utilisé dans IOError)
            local_output_dir.mkdir(parents=True, exist_ok=True)
            local_output = local_output_dir / output_filename
            
            # Boucle d'attente avec polling
            import time
            start_time = time.time()
            check_interval = 30  # Vérifier toutes les 30 sec
            
            while time.time() - start_time < timeout_seconds:
                try:
                    sftp = self.target_client.open_sftp()
                    sftp.stat(remote_output)
                    # Le fichier existe, le télécharger
                    if on_progress:
                        on_progress(f"Téléchargement en cours... ({local_output})")

                    print(f"[SFTP] Téléchargement de {remote_output} vers {local_output}")
                    sftp.get(remote_output, str(local_output))
                    try:
                        sftp.close()
                    except Exception:
                        pass

                    if on_progress:
                        on_progress(f"Vidéo téléchargée: {local_output}")
                    print(f"[SFTP] ✓ Vidéo téléchargée avec succès: {local_output}")
                    return local_output

                except IOError:
                    # Fichier pas encore généré — vérifier si le process est toujours vivant
                    # et si le log ne contient pas d'erreur fatale.
                    try:
                        pid = getattr(self, "remote_pid", None)
                        if pid:
                            _, out_pid, _ = self.target_client.exec_command(
                                f"kill -0 {pid} 2>/dev/null && echo alive || echo dead"
                            )
                            status = out_pid.read().decode().strip()
                            if status == "dead":
                                _, out_log, _ = self.target_client.exec_command(
                                    f"tail -30 {self.remote_dir}/tora_run.log 2>/dev/null || echo '(log vide)'"
                                )
                                log_tail = out_log.read().decode().strip()
                                print(f"[SSH] ✗ Le processus Tora (PID={pid}) s'est terminé sans produire de vidéo.")
                                print(f"[SSH] Dernières lignes du log distant:\n{log_tail}")
                                try:
                                    sftp.close()
                                except Exception:
                                    pass
                                if on_progress:
                                    on_progress("Erreur: processus Tora terminé prématurément (voir log ci-dessus)")
                                raise RuntimeError(
                                    f"Le processus Tora (PID={pid}) s'est terminé sans générer de vidéo.\n"
                                    f"Log distant (30 dernières lignes):\n{log_tail}"
                                )
                    except RuntimeError:
                        raise
                    except Exception as e_check:
                        print(f"[SSH] Avertissement: impossible de vérifier l'état du processus: {e_check}")

                    # Processus encore vivant (ou PID inconnu), continuer à attendre
                    if on_progress:
                        elapsed = int(time.time() - start_time)
                        on_progress(f"Génération en cours... ({elapsed}s écoulés)")
                    try:
                        sftp.close()
                    except Exception:
                        pass
                    time.sleep(check_interval)
            
            if on_progress:
                on_progress("Génération interrompue: dépassement du timeout")
            print("[SSH] ✗ Timeout: la vidéo n'a pas été générée dans le délai imparti")
            return None
            
        except Exception as e:
            if on_progress:
                on_progress(f"Erreur: {e}")
            print(f"[SSH] ✗ Erreur lors du téléchargement: {e}")
            return None
    
    def cleanup_remote(self) -> bool:
        """Supprime le répertoire de travail distant."""
        try:
            if not self.target_client:
                return False
            
            stdin, stdout, stderr = self.target_client.exec_command(
                f"rm -rf {self.remote_dir}"
            )
            print(f"[SSH] Nettoyage du répertoire distant: {self.remote_dir}")
            return True
        except Exception as e:
            print(f"[SSH] ✗ Erreur lors du nettoyage: {e}")
            return False


def generate_video_async(
    trajectory_file: Path,
    prompt: str,
    local_output_dir: Path,
    on_status: Callable[[str], None],
    on_error: Callable[[str], None],
    on_complete: Callable[[Optional[Path]], None],
):
    """
    Lance la génération vidéo dans un thread séparé.
    
    Args:
        trajectory_file: Chemin du fichier trajectoire
        prompt: Prompt textuel
        local_output_dir: Répertoire local de sortie
        on_status: Callback pour les mises à jour de statut
        on_error: Callback pour les erreurs
        on_complete: Callback pour la fin (reçoit le chemin de la vidéo ou None)
    """
    def _worker():
        # helper to call callbacks safely in the Qt main thread
        def _call_in_main(cb, *args):
            if cb is None:
                return
            try:
                QTimer.singleShot(0, lambda: cb(*args))
            except Exception:
                try:
                    cb(*args)
                except Exception:
                    pass
        try:
            ssh = ToraSSHManager(
                bastion_host="ssh.enst.fr",
                target_host="137.194.176.64",
                target_user="artishow_2026"
            )
            
            _call_in_main(on_status, "Connexion SSH en cours...")
            if not ssh.connect():
                _call_in_main(on_error, "Impossible de se connecter via SSH")
                return
            
            _call_in_main(on_status, "Envoi des fichiers...")
            if not ssh.upload_files(trajectory_file, prompt):
                _call_in_main(on_error, "Impossible d'envoyer les fichiers")
                ssh.disconnect()
                return
            
            _call_in_main(on_status, "Lancement de la génération...")
            if not ssh.launch_generation():
                _call_in_main(on_error, "Impossible de lancer la génération")
                ssh.disconnect()
                return
            
            # Attendre et télécharger
            result = ssh.wait_and_download(
                local_output_dir,
                on_progress=on_status
            )
            
            # Nettoyage
            ssh.cleanup_remote()
            ssh.disconnect()

            _call_in_main(on_complete, result)
            
        except Exception as e:
            _call_in_main(on_error, f"Erreur générale: {e}")
            _call_in_main(on_complete, None)
    
    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()