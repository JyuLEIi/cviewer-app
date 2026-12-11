import pandas as pd
import numpy as np

from DAM.MetaData import extract_data_cycle, extract_data_pattern

import os
from datetime import datetime
import tkinter as tk
from tkinter import filedialog


class CollectorPeriod:
    def __init__(self, dir_path: str):
        self.dir_path = dir_path
        self.project_files, self.label_file = ["metadata.xlsx"], "cycledata.csv"
        self.labeled_dir_name = "SUN_LABELED_DATA_PERIOD"
        self.label_folder = self.screen()

        # packed file names
        self.p_file, self.np_file = "Periodic.pkl", "Non-Periodic.pkl"

    def screen(self):
        walk = os.walk(self.dir_path, topdown=False)
        labeled, unlabeled, non_project = [], [], []
        for path, folder, file in walk:
            if all(i in file for i in self.project_files):
                if self.label_file in file:
                    labeled.append(path)
                else:
                    unlabeled.append(path)
            else:
                non_project.append(path)
        return dict(labeled=labeled, unlabeled=unlabeled, non_project=non_project)

    def extract_save(self):
        labeled = self.label_folder["labeled"]
        data_p, data_np = [], []
        # extract
        print(f"Total {len(labeled)} labeled folders {'were' if len(labeled) > 1 else 'was'} found.")
        for project_id, folder_path in enumerate(labeled):
            extract_p, extract_np = extract_data_cycle(dir_path=folder_path, table_name=self.label_file)
            data_p, data_np = data_p + extract_p, data_np + extract_np
            if project_id == 0 or project_id == len(labeled) - 1 or project_id % 10 == 0:
                print(f"{project_id + 1} / {len(labeled)} folders")
        # save
        date = datetime.strftime(datetime.today(), "%y%m%d")
        save_dir = f"{self.dir_path}/{self.labeled_dir_name}-{date}"
        if not os.path.exists(save_dir):
            os.mkdir(save_dir)
        pd.to_pickle(data_p, f"{save_dir}/{self.p_file}")
        pd.to_pickle(data_np, f"{save_dir}/{self.np_file}")

    def summary(self, sheet_name="metadata"):
        project_list = sorted(self.label_folder["labeled"] + self.label_folder["unlabeled"])
        total, undead, labeled = [], [], []
        for path in project_list:
            labeled.append(1 if path in self.label_folder["labeled"] else np.nan)
            # count number of flies (total / undead)
            df_meta = pd.read_excel(f"{path}/{self.project_files[0]}", sheet_name=sheet_name, index_col=[0])
            total_num = np.where(df_meta.iloc[:, 0].notna())[0].shape[0]
            if "dead" not in df_meta.columns:
                undead_num = np.nan
            else:
                undead_num = np.where(df_meta.loc[:, "dead"] != "Yes")[0].shape[0]
            total.append(total_num), undead.append(undead_num)
        project = [i[len(self.dir_path):] for i in project_list]
        df_sum = pd.DataFrame({"project": project, "total": total, "undead": undead,
                               "labeled": labeled})
        df_sum.to_csv(f"{self.dir_path}/Label_summary.csv")


class CollectorPattern:
    def __init__(self, dir_path: str):
        self.dir_path = dir_path
        self.project_files, self.label_file = ["metadata.xlsx"], "cycledata.csv"
        self.labeled_dir_name = "LABELED_DATA_PATTERN"
        self.label_folder = self.screen()

        # packed file names
        self.sp_file, self.nsp_file = "Same-Pattern.pkl", "Non-Same-Pattern.pkl"

    def screen(self):
        walk = os.walk(self.dir_path, topdown=False)
        labeled, unlabeled, non_project = [], [], []
        for path, folder, file in walk:
            if all(i in file for i in self.project_files):
                if self.label_file in file:
                    labeled.append(path)
                else:
                    unlabeled.append(path)
            else:
                non_project.append(path)
        return dict(labeled=labeled, unlabeled=unlabeled, non_project=non_project)

    def extract_save(self):
        labeled = self.label_folder["labeled"]
        data_sp, data_nsp = [], []
        # extract
        print(f"Total {len(labeled)} labeled folders {'were' if len(labeled) > 1 else 'was'} found.")
        for project_id, folder_path in enumerate(labeled):
            extract_sp, extract_nsp = extract_data_pattern(dir_path=folder_path, table_name=self.label_file)
            data_sp, data_nsp = data_sp + extract_sp, data_nsp + extract_nsp
            if project_id == 0 or project_id == len(labeled) - 1 or project_id % 10 == 0:
                print(f"{project_id + 1} / {len(labeled)} folders")
        # save
        date = datetime.strftime(datetime.today(), "%y%m%d")
        save_dir = f"{self.dir_path}/{self.labeled_dir_name}-{date}"
        if not os.path.exists(save_dir):
            os.mkdir(save_dir)
        pd.to_pickle(data_sp, f"{save_dir}/{self.sp_file}")
        pd.to_pickle(data_nsp, f"{save_dir}/{self.nsp_file}")

    def summary(self, sheet_name="metadata"):
        project_list = sorted(self.label_folder["labeled"] + self.label_folder["unlabeled"])
        total, undead, labeled = [], [], []
        for path in project_list:
            labeled.append(1 if path in self.label_folder["labeled"] else np.nan)
            # count number of flies (total / undead)
            df_meta = pd.read_excel(f"{path}/{self.project_files[0]}", sheet_name=sheet_name, index_col=[0])
            total_num = np.where(df_meta.iloc[:, 0].notna())[0].shape[0]
            if "dead" not in df_meta.columns:
                undead_num = np.nan
            else:
                undead_num = np.where(df_meta.loc[:, "dead"] != "Yes")[0].shape[0]
            total.append(total_num), undead.append(undead_num)
        project = [i[len(self.dir_path):] for i in project_list]
        df_sum = pd.DataFrame({"project": project, "total": total, "undead": undead,
                               "labeled": labeled})
        df_sum.to_csv(f"{self.dir_path}/Label_summary.csv")


# 将指定根目录下所有被 CViewer 打标的项目保存为 2 个 list 形式的 pkl：
# Periodic: [series, info, cycle]
# Non-periodic: [series, info]
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()

    root_dir = filedialog.askdirectory(title="Select the root directory",
                                       initialdir=os.getcwd())
    cl = CollectorPeriod(dir_path=root_dir)
    cl.extract_save()
    print("over")
