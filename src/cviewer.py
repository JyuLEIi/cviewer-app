# SPDX-License-Identifier: GPL-3.0-only

import copy
import datetime as dt
import json
import os
from pathlib import Path
import sys
import time as t
from datetime import timedelta

import matplotlib
import numpy as np
import openpyxl as opx
import pandas as pd
from PyQt6.QtCore import Qt, QAbstractTableModel
from PyQt6.QtGui import QAction, QIcon, QCloseEvent
from PyQt6.QtWidgets import (
    QMainWindow, QApplication, QWidget, QMenu,
    QLabel, QComboBox, QLineEdit, QListWidget,
    QTableView, QPushButton,
    QVBoxLayout, QFormLayout, QGridLayout, QHBoxLayout,
    QFileDialog, QMessageBox,
    QScrollArea, QSlider, QHeaderView,
    QSizePolicy
)
from qt_customized.adorn import AnimatedWidget, AnimatedMenu, apply_shadow

import pyqtgraph as pg
from scipy.stats import chi2

matplotlib.use('QtAgg')

APP_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = APP_ROOT / "assets"


def get_file(name_list: list, file_type: str, path: str = os.getcwd()):
    read_file = os.listdir(path=path)
    filter_type = []
    for file in read_file:
        if file.split('.')[-1] == file_type:
            filter_type.append(file)
    goals = []
    for un_name in filter_type:
        pure_name = un_name[:-len(file_type) - 1]
        able = True
        for name in name_list:
            if able:
                for start in range(0, len(pure_name) - len(name) + 1, 1):
                    if pure_name[start: start + len(name)] == name:
                        able = True
                        break
                    else:
                        able = False
            else:
                break
        if able:
            goals.append(un_name)
    return goals


def replace(string: str):
    il_char = ['/', '|', '?', '*', '<', '>', ':']
    for char in il_char:
        string = str(string).replace(char, '__')
    return string


def cut_space(str_cut: str):
    str_len = len(str_cut)
    not_s_left = 0
    not_s_right = str_len - 1
    for str_loc_l in range(0, str_len, 1):
        if str_cut[str_loc_l] != ' ':
            not_s_left = str_loc_l
            break
    for str_loc_r in range(str_len - 1, -1, -1):
        if str_cut[str_loc_r] != ' ':
            not_s_right = str_loc_r
            break
    str_n_s = str_cut[not_s_left: not_s_right + 1]
    return str_n_s


def genotype_experiment_group_frame(metadata_name: str, meta_sheet_name: str):
    menu = pd.read_excel(metadata_name, sheet_name=meta_sheet_name)
    menu.loc[:, 'genotype'] = menu.loc[:, 'genotype'].apply(lambda x: cut_space(str(x)) if not pd.isna(x) else x)
    menu.loc[menu.loc[:, "genotype"].isna(), "genotype"] = ""

    eg_list = []
    for i in range(menu.shape[0]):
        eg = menu.loc[i, 'experiment_group']
        if eg not in eg_list and not pd.isna(eg):
            eg_list.append(eg)
    gt_eg_frame = pd.DataFrame(index=np.arange(0, 50, 1), columns=eg_list)
    for eg in eg_list:
        i = 0
        f_eg = menu[menu.loc[:, 'experiment_group'] == eg]
        for j in range(f_eg.shape[0]):
            if not pd.isna(f_eg.iloc[j, 3]):
                under_f_eg = f_eg.iloc[j, 3]
                if under_f_eg not in gt_eg_frame.loc[:, eg].tolist():
                    gt_eg_frame.loc[i, eg] = under_f_eg
                    i = i + 1
    menu.loc[:, 'genotype'] = menu.loc[:, 'genotype'].apply(lambda x: replace(x) if not pd.isna(x) else x)
    gt_eg_frame = gt_eg_frame.map(lambda x: replace(x) if not pd.isna(x) else x)
    return gt_eg_frame, menu


def txt_table_2(df_meta: pd.DataFrame, ignore_dead: bool = True):
    if ignore_dead:
        df_meta = df_meta.loc[(df_meta.loc[:, 'file'].notna()) & (df_meta.loc[:, 'dead'] != 'Yes'), :]
    else:
        df_meta = df_meta.loc[df_meta.loc[:, 'file'].notna(), :]
    df_meta_drop = (df_meta.drop_duplicates(subset=['file', 'genotype', 'experiment_group'], keep='first')
                    .drop(labels=['region_id', 'dead'], axis=1))
    rid_column = []
    for group_id in range(0, df_meta_drop.shape[0], 1):
        df_group = df_meta_drop.loc[df_meta_drop.index[group_id], :]
        file_name, geno, exp = df_group.loc['file'], df_group.loc['genotype'], df_group.loc['experiment_group']

        group_df = df_meta.loc[(df_meta.loc[:, 'file'] == file_name) & (df_meta.loc[:, 'genotype'] == geno) &
                               (df_meta.loc[:, 'experiment_group'] == exp), :]
        rid_column.append(str((group_df.loc[:, 'region_id'].astype(int)).to_list())[1:-1])
    df_meta_drop.insert(column='region_id', value=rid_column, loc=1)
    return df_meta_drop


def txt2df_2(txt_path: str):
    if not os.path.exists(txt_path):
        return None
    with open(txt_path, 'r') as f:
        txt_list = [line.split(sep='\t') for line in f.read().splitlines()]
    df_txt = pd.DataFrame(txt_list)
    return df_txt


def ge_summary_gt(folder_path: str, parent, xlsx_name: str = 'metadata.xlsx',
                  sheet_name: str = 'metadata'):
    folder_xlsx = get_file(name_list=[], file_type='xlsx', path=folder_path)
    if xlsx_name not in folder_xlsx:
        QMessageBox.critical(parent, 'Error: file', f'Expected {xlsx_name} does not exist!',
                             buttons=QMessageBox.StandardButton.Ok, defaultButton=QMessageBox.StandardButton.Ok)
        raise Exception('No such xlsx file exists in this folder.')
    sheets = opx.load_workbook(filename=f'{folder_path}/{xlsx_name}').sheetnames
    if sheet_name not in sheets:
        QMessageBox.critical(parent, 'Error: Excel Sheet', f'Expected {sheet_name} does not exist!',
                             buttons=QMessageBox.StandardButton.Ok, defaultButton=QMessageBox.StandardButton.Ok)
        raise Exception(f'No such sheet exists in {xlsx_name}.')
    gt_eg_frame, menu = genotype_experiment_group_frame(metadata_name=f'{folder_path}/{xlsx_name}',
                                                        meta_sheet_name=sheet_name)
    return gt_eg_frame, menu


def insert_row_2(df_inserted: pd.DataFrame, loc: int, nrows: int, interval: dt.timedelta = dt.timedelta(seconds=60),
                 freq: str = 'min'):
    series_sample = df_inserted.iloc[0, :]
    series_sample.iloc[10:] = np.nan
    insert_df = pd.DataFrame([series_sample.to_list() for _ in range(nrows)], columns=series_sample.index)
    if loc <= 0:
        start = df_inserted.iloc[0, 1] - nrows * interval
        insert_df.iloc[:, 1] = pd.date_range(start=start, periods=nrows, freq=freq)
        df_fin = pd.concat([insert_df, df_inserted], axis=0).reset_index(drop=True)
    elif 0 < loc < df_inserted.shape[0]:
        start = df_inserted.iloc[loc - 1, 1]
        insert_df.iloc[:, 1] = pd.date_range(start=start, periods=nrows + 1, freq=freq)[1:]
        df_fin = (pd.concat([df_inserted.iloc[:loc, :], insert_df, df_inserted.iloc[loc:, :]], axis=0)
                  .reset_index(drop=True))
    else:
        loc = df_inserted.shape[0]
        start = df_inserted.iloc[loc - 1, 1]
        insert_df.iloc[:, 1] = pd.date_range(start=start, periods=nrows + 1, freq=freq)[1:]
        df_fin = (pd.concat([df_inserted, insert_df], axis=0).reset_index(drop=True))
    return df_fin


def txt_extract_2(df_row: pd.DataFrame, time_shifting_d: int, keep_left: bool,
                  txt_dir: str or None = None, dd_start: bool = True, min_days: int = 5):
    file_name = df_row.loc['file'] if txt_dir is None else f"{txt_dir}/{df_row.loc['file']}"
    rid_list = [int(rid) for rid in df_row.loc['region_id'].split(', ')]

    start = df_row.loc['start_datetime']
    end = df_row.loc['stop_datetime']
    if type(start) is str:
        start = dt.datetime.strptime(start, "%Y-%m-%d %H:%M:%S")
    if type(end) is str:
        try:
            end = dt.datetime.strptime(end, "%Y-%m-%d %H:%M:%S")
        except:
            end = dt.datetime.strptime(end, "%Y-%m-%d")

    dd_meta = (end - start).days
    if dd_meta < time_shifting_d:
        time_shifting_d = max(dd_meta, min_days)
    if dd_start and int(df_row.loc['LD_days']) != 0:
        start_time = start + dt.timedelta(days=int(df_row.loc['LD_days']))
    else:
        start_time = start
    end_time = start_time + dt.timedelta(days=time_shifting_d)

    rid_array = np.array([info_id for info_id in range(0, 10, 1)] + [fly + 9 for fly in rid_list])
    df_txt = txt2df_2(file_name)
    if df_txt is None:
        return pd.DataFrame(np.empty(shape=(0, rid_array.shape[0]))), []
    df_txt = df_txt.loc[df_txt.iloc[:, 0] != "", :]
    rid_array = rid_array[rid_array < df_txt.shape[1]]
    df_txt = df_txt.iloc[:, rid_array]
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1] + np.array([' ' for _ in range(df_txt.shape[0])]) + df_txt.iloc[:, 2]
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1].apply(lambda x: dt.datetime.strptime(x, '%d %b %y %H:%M:%S'))
    df_txt = df_txt.loc[(start_time <= df_txt.iloc[:, 1]) & (df_txt.iloc[:, 1] <= end_time), :]
    if df_txt.empty:
        if keep_left:
            return df_txt, df_txt.iloc[:, 2].to_list()
        else:
            return df_txt.iloc[:, 10:], df_txt.iloc[:, 2].to_list()
    # Keep a regular one-minute axis when the source file contains timestamp gaps.
    accu_insert = 0
    if (df_txt.iloc[0, 1] - start_time).total_seconds() < 110:
        time_diff = ((df_txt.iloc[1:, 1].reset_index(drop=True) - df_txt.iloc[:-1, 1].reset_index(drop=True))
                     .map(lambda x: x.total_seconds()))
        diff_loc = time_diff.loc[time_diff > 110].index
        if len(diff_loc) > 0:
            for insert_loc in diff_loc:
                insert_num = int(round(time_diff.loc[insert_loc] / 60, 0) - 1)
                df_txt = insert_row_2(df_txt, loc=insert_loc + 1 + accu_insert, nrows=insert_num,
                                      interval=dt.timedelta(seconds=60), freq='min')
                accu_insert = accu_insert + insert_num
    else:
        time_diff = (df_txt.iloc[:, 1].reset_index(drop=True) -
                     pd.concat([pd.DataFrame([start_time]), df_txt.iloc[:-1, 1]], axis=0, ignore_index=True)
                     .T.reset_index(drop=True)).map(lambda x: x.total_seconds())
        diff_loc = time_diff.loc[time_diff > 110].index
        if len(diff_loc) > 0:
            for insert_loc in diff_loc:
                insert_num = int(round(time_diff.loc[insert_loc] / 60, 0) - 1)
                df_txt = insert_row_2(df_txt, loc=insert_loc + accu_insert, nrows=insert_num,
                                      interval=dt.timedelta(seconds=60), freq='min')
                accu_insert = accu_insert + insert_num
    df_txt.iloc[:, 2] = df_txt.iloc[:, 1].apply(lambda x: str(x).split(' ')[-1])
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1].apply(lambda x: (x - start_time).days)
    df_txt.iloc[:, 0] = 0
    df_txt.reset_index(drop=True, inplace=True)
    if keep_left:
        return df_txt  # , df_txt.iloc[:, 2].to_list()
    else:
        return df_txt.iloc[:, 10:]  # , df_txt.iloc[:, 2].to_list()


def date_process(df: pd.DataFrame, start_datetime: str, days: int = 10):
    """
    Align date/time columns to the midnight preceding the declared start time.

    The extra date is used as a sentinel so rows shifted outside the requested
    range can be removed consistently.
    """
    date_list = list(
        pd.date_range(start=str(start_datetime).split(sep=' ')[0], periods=days + 1, freq='D'))
    target_t0 = []
    for i in date_list:
        date = t.strptime(str(i), '%Y-%m-%d %H:%M:%S')
        date = t.strftime('%d %b %y', date)
        target_t0.append(date)
    df_txt = df
    if df_txt.empty:
        return df_txt, df_txt
    df_txt.iloc[:, 1] = pd.to_datetime(df_txt.iloc[:, 1], format='%d %b %y')
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1].apply(lambda x: x.strftime(format='%d %b %y'))
    df_txt_d = df_txt.loc[df_txt.loc[:, 1].isin(target_t0), :]

    base_time_txt = dt.datetime.strptime(str(start_datetime), '%Y-%m-%d %H:%M:%S')
    start_time = dt.datetime.strptime(str(start_datetime).split(sep=' ')[0] + ' 00:00:00', '%Y-%m-%d %H:%M:%S')
    diff = base_time_txt - start_time
    df_txt_d.iloc[:, 1] = df_txt_d.iloc[:, 1] + ' ' + df_txt_d.iloc[:, 2]
    df_txt_d.iloc[:, 1] = pd.to_datetime(df_txt_d.iloc[:, 1], format='%d %b %y %H:%M:%S')
    df_txt_d.iloc[:, 1] = df_txt_d.iloc[:, 1] - diff

    def rewrite_time(series: pd.Series):
        series.iloc[2] = series.iloc[1].strftime(format='%H:%M:%S')

    df_txt_d.apply(rewrite_time, axis=1)
    df_txt_d.iloc[:, 1] = df_txt_d.iloc[:, 1].apply(lambda x: x.strftime(format='%d %b %y'))

    df_txt_d = df_txt_d.loc[df_txt_d.loc[:, 1].isin(target_t0[:-1]), :]
    return df_txt_d


def bin_series(series_array: np.ndarray, bin_length: int):
    remain_values = series_array.shape[0] % bin_length
    if remain_values != 0:
        padding_length = bin_length - remain_values
        series_array = np.concatenate([series_array, np.zeros(shape=[padding_length])], axis=0)
    series_reshape = np.reshape(series_array, (series_array.shape[0] // bin_length, bin_length))
    new_series = np.mean(series_reshape, axis=1)
    if remain_values != 0:
        new_series[-1] = new_series[-1] * (bin_length / remain_values)
    return new_series


class PyQtGraphDP(QWidget):
    def __init__(self, parent=None, plot_nrows: int = 13, min_height: int = 15):
        super(PyQtGraphDP, self).__init__()
        self.parent = parent
        self.plot_nrows = plot_nrows
        self.min_height = min_height

        self.layout = QGridLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.pen = pg.mkPen(color=(0, 0, 0))
        self.x0, self.height = np.array([0]), np.array([0])
        self.record_check = False

        self.plot_widgets = []
        for plot_id in range(plot_nrows):
            bar_item = pg.BarGraphItem(x0=self.x0, width=1, height=self.height, pen=self.pen)
            v_line_item = pg.InfiniteLine(angle=90, movable=True, pen="grey")
            p_widget = self.plot_widget_style(pg.PlotWidget(), f"{plot_id}")
            p_widget.addItem(bar_item)
            p_widget.addItem(v_line_item)
            p_widget.getAxis("left").setLabel(text=f"{plot_id}")
            # fill the regions to highlight
            fill_between = pg.FillBetweenItem(pg.PlotDataItem(self.x0, self.height, pen="orange"),
                                              pg.PlotDataItem(self.x0, self.height, pen="orange"),
                                              brush=(255, 153, 51, 60))
            p_widget.addItem(fill_between)
            self.plot_widgets.append(p_widget)
            self.layout.addWidget(p_widget, plot_id, 0)
        self.setLayout(self.layout)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def reset_parent(self, new_parent):
        self.setParent(new_parent)

    def plot_widget_style(self, pw: pg.PlotWidget, label: str):
        pw.setMinimumHeight(self.min_height)
        pw.setBackground("w")
        pw.setYRange(0., 1.)

        # Get the left axis object
        plot_item = pw.getPlotItem()
        left_axis = plot_item.getAxis("left")

        # Hide ticks and tick labels but keep axis label
        left_axis.setStyle(showValues=False,  # Hide tick labels
                           tickLength=0)  # Hide ticks (set length to 0 pixels)

        # Remove axis line while keeping label
        left_axis.setPen(None)  # Hide the vertical axis line

        # Configure axis label
        left_axis.setLabel(f"{label}", color='k')  # Customize text/color/size

        # Completely hide bottom axis
        plot_item.hideAxis("bottom")

        # Adjust margins to accommodate label
        plot_item.layout.setContentsMargins(3, 0, 0, 0)  # Left margin for label space

        # Size policy
        pw.setSizePolicy(QSizePolicy.Policy.Expanding,
                         QSizePolicy.Policy.MinimumExpanding)

        return pw

    @staticmethod
    def padding(a: np.array, target_len: int):
        a_len = a.shape[0]
        if a_len >= target_len:
            return a[:target_len]
        else:
            return np.concatenate([a, np.repeat(0, target_len - a_len)], axis=0)

    def double_plot(self, cycle: int or float, loco_series: np.array, bin_length: int = 30):
        # double plot array
        loco_series = bin_series(loco_series, bin_length)
        cycle = int(cycle * (60 / bin_length))
        nrows, remain_point_num = loco_series.shape[0] // cycle, loco_series.shape[0] % cycle
        # forge array
        base_array = np.reshape(loco_series[:nrows * cycle], (nrows, cycle))
        empty_array = np.repeat(0, cycle).reshape((1, -1))
        if remain_point_num > 0:
            tail_array = self.padding(loco_series[-remain_point_num:], cycle).reshape((1, -1))
        else:
            tail_array = empty_array

        # concatenate, bin & normalize
        left_array = np.concatenate([base_array, tail_array], axis=0)
        right_array = np.concatenate([base_array[1:, :], tail_array, empty_array], axis=0)
        dp_array = np.concatenate([left_array, right_array], axis=1)

        len_bin_array = dp_array.shape[1]
        adjust_nrows = self.plot_nrows - dp_array.shape[0]
        if adjust_nrows > 0:
            dp_array = np.concatenate([dp_array, np.zeros((adjust_nrows, len_bin_array))], axis=0)
        elif adjust_nrows < 0:
            dp_array = dp_array[:self.plot_nrows]

        max_v = np.max(dp_array)
        dp_array = dp_array / max_v if max_v > 0 else dp_array

        highlight_rows = []
        if hasattr(self.parent, "highlight"):
            if type(self.parent.highlight) is tuple:
                start, end = self.parent.highlight
                highlight_rows = [i for i in range(start, end+1)]

        x_len = dp_array.shape[1]
        for dp_row in range(dp_array.shape[0]):
            pi = self.plot_widgets[dp_row].getPlotItem().items[0]
            pi.setOpts(x0=np.arange(x_len), height=dp_array[dp_row])
            pi = self.plot_widgets[dp_row].getPlotItem().items[1]
            pi.setPos(cycle)
            # highlight
            pi = self.plot_widgets[dp_row].getPlotItem().items[2]
            if self.record_check:
                if dp_row in highlight_rows or dp_row+1 in highlight_rows:
                    x2 = np.arange(cycle, cycle * 2 + 1) if dp_row+1 in highlight_rows else np.array([])
                    x1 = (np.arange(cycle) if x2.size == 0 else np.arange(cycle+1)) \
                        if dp_row in highlight_rows else np.array([])
                    x = np.concatenate([x1, x2], axis=0)
                    y1, y2 = np.min(dp_array[dp_row]), np.max(dp_array[dp_row])
                    pi.setCurves(pg.PlotDataItem(x, np.repeat(y1, x.shape[0]), pen="orange"),
                                 pg.PlotDataItem(x, np.repeat(y2, x.shape[0]), pen="orange"))
                else:
                    pi.setCurves(pg.PlotDataItem(self.x0, self.height, pen="orange"),
                                 pg.PlotDataItem(self.x0, self.height, pen="orange"))
            else:
                pi.setCurves(pg.PlotDataItem(self.x0, self.height, pen="orange"),
                             pg.PlotDataItem(self.x0, self.height, pen="orange"))
        self.record_check = False


    def null_fig(self):
        for dp_row in range(self.plot_nrows):
            pi = self.plot_widgets[dp_row].getPlotItem().items[0]
            pi.setOpts(x0=self.x0, height=self.height)


class PyQtGraphQp(QWidget):
    def __init__(self, parent=None, min_height: int = 15):
        super(PyQtGraphQp, self).__init__()
        self.setParent(parent)
        self.min_height = min_height

        self.layout = QGridLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.pen_c, self.pen_r = pg.mkPen(color="#ff9671"), pg.mkPen(color="#008cca")
        self.pen_v = pg.mkPen(color="#9933FF")
        self.x, self.y = np.array([0]), np.array([0])

        cycle_qp_item = pg.PlotDataItem(x=self.x, y=self.y, pen=self.pen_c)
        ref_qp_item = pg.PlotDataItem(x=self.x, y=self.y, pen=self.pen_r)
        v_qp_item = pg.InfiniteLine(pos=0, angle=90, pen=self.pen_v)
        self.p_widget = self.plot_widget_style(pg.PlotWidget())
        self.p_widget.addItem(cycle_qp_item)
        self.p_widget.addItem(ref_qp_item)
        self.p_widget.addItem(v_qp_item)
        self.layout.addWidget(self.p_widget, 0, 0)
        self.setLayout(self.layout)

        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def reset_parent(self, new_parent):
        self.setParent(new_parent)

    def plot_widget_style(self, pw: pg.PlotWidget):
        pw.setMinimumHeight(self.min_height)

        pw.setBackground("w")
        pw.setYRange(0., 1.)

        # Remove padding around the plot
        pw.getPlotItem().setContentsMargins(0, 0, 0, 0)
        # Set size policy for proper scaling
        pw.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.MinimumExpanding)
        pw.enableAutoRange()

        return pw

    def qp_bar(self, chi2_df: pd.DataFrame):
        # cycle's Qp
        pi_c = self.p_widget.getPlotItem().items[0]
        curve_c = chi2_df.loc[:, "Qp"].to_numpy() - chi2_df.loc[:, "chi2 power"].to_numpy()
        pi_c.setData(x=chi2_df.loc[:, "cycle"].to_numpy(), y=curve_c)

        # Qp when P value is specific threshold
        pi_r = self.p_widget.getPlotItem().items[1]
        curve_r = chi2_df.loc[:, "Qp"].to_numpy()
        pi_r.setData(x=chi2_df.loc[:, "cycle"], y=curve_r)

    def current_qp(self, pos: int):
        pi_v = self.p_widget.getPlotItem().items[2]
        pi_v.setPos(pos)

    def null_fig(self):
        for item_id in range(2):
            pi = self.p_widget.getPlotItem().items[item_id]
            pi.setOpts(x=self.x, y=self.y)


class TableModel(QAbstractTableModel):
    def __init__(self, data):
        super(TableModel, self).__init__()
        self._data = data

    def data(self, index, role):
        if role == Qt.ItemDataRole.DisplayRole:
            value = self._data.iloc[index.row(), index.column()]

            if isinstance(value, float):
                return str(round(value, 3))

            else:
                return str(value)

    def rowCount(self, index):
        return self._data.shape[0]

    def columnCount(self, index):
        return self._data.shape[1]

    def headerData(self, section, orientation, role):
        # section is the index of the column/row.
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return str(self._data.columns[section])

            if orientation == Qt.Orientation.Vertical:
                return str(self._data.index[section])


class TableWidgetA(QWidget):
    def __init__(self, data: pd.DataFrame, *args):
        super(TableWidgetA, self).__init__(*args)
        self.tableview = QTableView()
        self.tableview.setModel(TableModel(data))

        self.tableview.setAlternatingRowColors(True)
        self.tableview.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

        layout = QVBoxLayout()
        layout.addWidget(self.tableview)
        self.setLayout(layout)

    def __call__(self, data):
        tablemodel = TableModel(data)
        self.tableview.setModel(tablemodel)


def button_action(parent, text: str, tip: str or None, check_able: bool = False):
    action = QAction(text, parent)
    action.setCheckable(check_able)
    if tip is not None:
        action.setStatusTip(tip)
    return action


def add_actions(menu, actions: list):
    for action_id in range(0, len(actions), 1):
        action = actions[action_id]
        menu.addAction(action)
        if action_id != len(actions) - 1:
            menu.addSeparator()


class WidgetPlotUnit(QWidget):
    def __init__(self, canvas, plot_id: int, detail_win, adjust_win, *args, **kwargs):
        QWidget.__init__(self, *args, **kwargs)
        self.layout = QVBoxLayout()
        self.canvas = canvas
        self.scroll = QScrollArea(self)
        self.scroll.setWidget(self.canvas)
        self.scroll.setWidgetResizable(True)
        self.layout.addWidget(self.scroll)

        self.down_layout = QFormLayout()
        self.qcb_period = QComboBox()
        self.qcb_period.addItems(["Yes", "No", "Unknown"])
        self.cycle_linedit = QLineEdit('')
        self.down_layout.addRow(self.qcb_period, self.cycle_linedit)
        self.layout.addLayout(self.down_layout)
        self.setLayout(self.layout)

        self.plot_id = plot_id
        self.menu = AnimatedMenu(self)
        self.detail_win = detail_win
        self.adjust_win = adjust_win

        # Mark the project dirty when a per-trace status changes.
        self.qcb_period.currentIndexChanged.connect(self.changed)
        self.cycle_linedit.textChanged.connect(self.changed)

    def check(self):
        select = self.qcb_period.currentIndex()
        if select == 0:
            return True
        elif select == 1:
            return False
        else:
            return np.nan

    def contextMenuEvent(self, event):
        self.menu = AnimatedMenu(self)
        detail = self.menu.addAction("Detailed info")
        adjust = self.menu.addAction("Adjust")

        detail.triggered.connect(self.detail_info)
        adjust.triggered.connect(self.adjust)

        self.menu.exec(event.globalPos())

    def detail_info(self):
        try:
            self.detail_win.refresh(self.plot_id)
            self.detail_win.show()
        except:
            QMessageBox.warning(self, "Invalid plot", f"No data are available for plot {self.plot_id}.")

    def adjust(self):
        self.adjust_win.show()
        self.adjust_win.refresh(self.plot_id)

    def changed(self):
        if not self.canvas.parent.project.need_submit:
            self.canvas.parent.project.need_submit = True


class MainWindowENMul(QMainWindow):
    def __init__(self, config_name: str | Path = APP_ROOT / "config.local.json", *args, **kwargs):
        super(MainWindowENMul, self).__init__(*args, **kwargs)
        self.setWindowTitle("CViewer")
        self.setWindowIcon(QIcon(str(ASSETS_DIR / 'cvx_icon.png')))
        self.setGeometry(100, 100, 1280, 720)
        self.nest_row, self.nest_col = 4, 5

        self.config = Config(config_name=config_name)
        self.config_dict = self.config.config

        self.chi2_config = Chi2Config(parent=self)
        self.dp = DoublePlotConfig(parent=self)
        self.project_setup = ProjectSetup(parent=self)
        self.refresh_project = RefreshWin(parent=self)
        self.submit_save = SubmitSaveWin(parent=self)
        self.detail_info = DetailedInfo(parent=self)
        self.adjust_win = AdjustWin(parent=self)
        self.dp_widget = NestMulPlot(parent=self, nrow=self.nest_row, ncol=self.nest_col)

        layout0 = QGridLayout()
        layout00 = QGridLayout()
        layout01 = QFormLayout()
        layout0.addLayout(layout01, 0, 0, 1, 3)
        layout0.addLayout(layout00, 0, 3, 1, 2)

        self.submit_pb = QPushButton('Submit')
        self.next_pb = QPushButton('Next')
        self.pre_pb = QPushButton('Previous')
        apply_shadow(self.submit_pb), apply_shadow(self.next_pb), apply_shadow(self.pre_pb)
        layout00.addWidget(self.dp_widget, 0, 0, 1, 1, Qt.AlignmentFlag.AlignTop)  # double plot
        layout_submit = QGridLayout()
        layout_submit.addWidget(QLabel('Operation'), 0, 0, 1, 1, Qt.AlignmentFlag.AlignCenter)
        layout_submit.addWidget(self.submit_pb, 0, 1, 1, 1, Qt.AlignmentFlag.AlignCenter)
        layout_submit.addWidget(QLabel('Transition'), 0, 2, 1, 1, Qt.AlignmentFlag.AlignCenter)
        layout_submit.addWidget(self.pre_pb, 0, 3, 1, 1, Qt.AlignmentFlag.AlignCenter)
        layout_submit.addWidget(self.next_pb, 0, 4, 1, 1, Qt.AlignmentFlag.AlignCenter)
        layout00.addLayout(layout_submit, 3, 0, 1, 1, Qt.AlignmentFlag.AlignBottom)

        self.qcb_txt = QComboBox()
        self.qcb_rid = QComboBox()
        layout01.addRow(QLabel('Txt name'), self.qcb_txt)  # txt in project
        layout01.addRow(QLabel('Region group'), self.qcb_rid)  # multi-rids group id in txt
        self.pb_apply_s = QPushButton('Apply status')
        self.qcb_status = QComboBox()
        self.qcb_status.addItems(['Yes', 'No', 'Unknown'])
        self.pb_apply_m = QPushButton('Apply mode')
        self.qcb_mode = QComboBox()
        self.qcb_mode.addItems(['24hr', 'Chi2'])
        self.rir_linedit = QLineEdit()
        layout01.addRow(QLabel('Region id range'), self.rir_linedit)
        layout01.addRow(self.pb_apply_s, self.qcb_status)
        layout01.addRow(self.pb_apply_m, self.qcb_mode)
        # chi2 test results DataFrame
        self.table = pd.DataFrame(index=[], columns=['chi2_power', 'chi2_cycle', 'max_Qp', 'P_value'])
        self.meta_table = pd.DataFrame(index=[], columns=['file', 'region_id', 'dead', 'genotype',
                                                          'experiment_group', 'start_datetime',
                                                          'stop_datetime', 'sex', 'temperature', 'rearing',
                                                          'DD_start', 'LD_days'])
        self.chi2_df_model = TableWidgetA(self.table)
        self.meta_df_model = TableWidgetA(self.meta_table)
        layout01.addRow(self.chi2_df_model)
        layout01.addRow(self.meta_df_model)
        menu = self.menuBar()
        menu_file = menu.addMenu('&File')
        menu_config = menu.addMenu('&Config')
        menu_tool = menu.addMenu('&Tools')
        menu_info = menu.addMenu('&About')
        self.f1 = button_action(self, 'Open project', 'Open a folder with text files and metadata.xlsx')
        self.f2 = button_action(self, 'Project setup', 'Setup parameters for project file process')
        self.f3 = button_action(self, 'Save', 'Save recording csv file')
        self.f4 = button_action(self, 'Save as', 'Save nemed recording csv file in specific directory')
        self.c1 = button_action(self, 'Chi2 periodogram', 'Set parameters of chi square periodogram(CSP)')
        self.c2 = button_action(self, 'Double plot', 'Set graph parameters of double plot')
        self.c3 = button_action(self, 'Qp bar', 'Set graph parameters of Qp bar')
        self.t1 = button_action(self, 'Double plots', 'Draw double plots of series in current project')
        self.t2 = button_action(self, 'Chi square periodogram', 'Calculate CSP of all series in current project')
        self.t3 = button_action(self, 'Lomb-Scargle periodogram',
                                'Calculate Lomb-Scargle periodogram of all series in current project')
        self.i1 = button_action(self, 'Paper', 'Welcome to cite this paper!')
        self.i2 = button_action(self, 'Developer', 'Developer and supporters')
        self.i3 = button_action(self, 'About HUBU', 'Affiliation Hubei University, Wuhan, China')
        add_actions(menu_file, [self.f1, self.f2, self.f3, self.f4])
        add_actions(menu_config, [self.c1, self.c2, self.c3])
        add_actions(menu_tool, [self.t1, self.t2, self.t3])
        add_actions(menu_info, [self.i1, self.i2, self.i3])

        widget = AnimatedWidget()
        widget.setLayout(layout0)
        self.setCentralWidget(widget)

        self.project = None
        self.project_path = self.config_dict['project_path']
        self.csv_path = self.config_dict['csv_path']
        self.threshold = self.config_dict['csp']['threshold']
        self.default_status = self.config_dict['multi_mode']['default_status']
        self.show_cycle = self.config_dict['multi_mode']['show_cycle']
        self.show_table = ()
        if type(self.csv_path) is str:
            if len(self.csv_path) == 0 or self.csv_path.split('.')[-1] != 'csv':
                self.csv_path = f'{self.project_path}/cycledata.csv'
        self.current_dir = ''
        self.qcb_mode.setCurrentIndex(self.show_cycle)
        self.init()
        self.show()
        self.f1.triggered.connect(self.select_project)
        self.f2.triggered.connect(self.f2_project_setup)
        self.f3.triggered.connect(self.save)
        self.f4.triggered.connect(self.save_as)
        self.c1.triggered.connect(self.c1_chi2_periodogram)
        self.c2.triggered.connect(self.c2_double_plot)

        self.pre_pb.clicked.connect(self.act_pre_pb)
        self.next_pb.clicked.connect(self.act_next_pb)
        self.qcb_rid.currentIndexChanged.connect(self.tip_act_qcb_rid)
        self.qcb_txt.currentIndexChanged.connect(self.tip_act_qcb_txt)
        self.submit_pb.clicked.connect(self.act_submit_pb)
        self.pb_apply_s.clicked.connect(self.act_pb_status)
        self.pb_apply_m.clicked.connect(self.act_pb_mode)

    def ui_update(self, write_select: bool = False, if_init: bool = False):
        self.qcb_txt.clear()
        code_txt_list = [f"{x}-{y}" for x, y in enumerate(self.project.txt_name_list)]
        self.qcb_txt.addItems(code_txt_list)
        self.qcb_txt.setCurrentIndex(self.project.controller.txt_id)
        self.qcb_rid.clear()
        self.qcb_rid.addItems([str(i) for i in self.project.rid_group])
        self.qcb_rid.setCurrentIndex(self.project.controller.rid_id)
        self.rir_linedit.clear()
        self.rir_linedit.setPlaceholderText(str(list(self.project.controller.check()[2]))[1:-1])
        if if_init:
            self.update_dp()
            self.project.write_info(write_select=write_select, empty_select=False)
            self.show_table = self.project.show_info()
        else:
            self.show_table = self.project.show_info()
            self.update_dp()
            self.project.write_info(write_select=write_select, empty_select=False)
        self.chi2_df_model(self.show_table[1])
        self.meta_df_model(self.show_table[0])

        self.project.need_submit = False

    def update_dp(self):
        if self.show_cycle == 0:
            self.dp_widget.plot(cycles=24., chi2_cycles=self.project.pred_cycle(), loco_series=self.project.rid_series,
                                bin_length=self.config_dict['double_plot']['bin_length'], normalize=False)
        elif self.show_cycle == 1:
            df_select = self.project.info_table.loc[(self.project.info_table.loc[:, 'file'] == self.project.txt_name)
                                                    & (self.project.info_table.loc[:, 'region_id'].
                                                        isin(self.project.rid)), ["periodic_pattern", "select_cycle"]]
            if df_select.empty:
                self.dp_widget.clear()
            else:
                cycles, periods = (df_select.loc[:, "select_cycle"].to_numpy(),
                                   df_select.loc[:, "periodic_pattern"].to_numpy())
                # cycle
                pred_cycles = self.project.pred_cycle()
                for c_id in np.where([np.isnan(i) for i in cycles])[0]:
                    cycles[c_id] = pred_cycles[c_id]
                cycles = list(cycles)
                # periodicity
                pred_periods = self.project.pred_period()
                for p_id in np.where([np.isnan(i) for i in periods])[0]:
                    periods[p_id] = pred_periods[p_id]
                periods = list(periods)

                self.dp_widget.plot(cycles=cycles, chi2_cycles=self.project.pred_cycle(),
                                    loco_series=self.project.rid_series, periodic_patterns=periods,
                                    bin_length=self.config_dict['double_plot']['bin_length'], normalize=False)
        self.show()

    def init(self):
        if len(self.project_path) != 0 and os.path.exists(self.project_path):
            self.current_dir = self.project_path
            self.project = ProjectGroup(parent=self, time_shifting=self.config_dict['time_shifting'],
                                        directory_name=self.project_path,
                                        xlsx_name=self.config_dict['xlsx_name'],
                                        sheet_name=self.config_dict['sheet_name'],
                                        info_cols_num=self.config_dict['info_cols_num'])
            if not self.project.bad:
                self.project.load_project_txt()
                self.project.extract_series()
                self.project.csp(test_range=self.config_dict['csp']['test_range'],
                                 interval=self.config_dict['csp']['interval'],
                                 threshold=self.config_dict['csp']['threshold'])
                self.config_dict['csv_path'] = f'{self.project_path}/cycledata.csv'
                self.config.renew()
                self.ui_update(if_init=True)
            else:
                self.dp_widget.clear(0)
        else:
            self.project = ProjectGroup(parent=self, time_shifting=self.config_dict['time_shifting'],
                                        directory_name=self.project_path,
                                        xlsx_name=self.config_dict['xlsx_name'],
                                        sheet_name=self.config_dict['sheet_name'],
                                        info_cols_num=self.config_dict['info_cols_num'])
            self.dp_widget.clear(0)
    def select_project(self):
        new_project = ProjectGroup(parent=self, time_shifting=self.config_dict['time_shifting'],
                                   xlsx_name=self.config_dict['xlsx_name'], sheet_name=self.config_dict['sheet_name'],
                                   info_cols_num=self.config_dict['info_cols_num'],
                                   current_dir=self.project.directory_name)
        if new_project.bad:
            return 0
        else:
            if new_project.if_replace:
                self.project = new_project
                self.csv_path = f"{self.project.directory_name}/cycledata.csv"
                self.config_dict['csv_path'] = self.csv_path
                self.config_dict['project_path'] = str(self.project.directory_name)
                self.config.renew()
                self.project.load_project_txt()
                self.project.extract_series()
                self.project.csp(test_range=self.config_dict['csp']['test_range'],
                                 interval=self.config_dict['csp']['interval'],
                                 threshold=self.config_dict['csp']['threshold'])
                self.ui_update()
            else:
                self.refresh_project.refresh(current_dir=self.project.directory_name,
                                             target_dir=new_project.directory_name)
                self.refresh_project.show()

    def a_window(self, text: str, info: str):
        msg = QMessageBox()

        msg.setText(text)
        msg.setInformativeText(info)
        msg.setWindowTitle('Warning')
        msg.exec()

    def save_as(self):
        csv_path = QFileDialog.getSaveFileName(self, 'Save cycle records as csv', 'manual cycles(*.csv)')
        if csv_path is not None:
            if len(csv_path) != 0:
                # project write and save
                try:
                    self.project.save_info(save_path=csv_path)
                except:
                    self.a_window(f'Invalid csv path: {csv_path}',
                                  f'Tap save in menu to Save in project folder(recommended)')

    def save(self):
        try:
            self.project.save_info(save_path=f"{self.csv_path}")
        except:
            default_path = f'{self.project_path}/cycledata.csv'
            self.a_window(f'Invalid csv path: {self.csv_path}', f'Save in {default_path} later')
            self.project.save_info(save_path=default_path)
        self.project.need_save = False

    def f2_project_setup(self):
        self.project_setup.init_setup()
        self.project_setup.show()

    def c1_chi2_periodogram(self):
        self.chi2_config.show()

    def c2_double_plot(self):
        self.dp.show()

    def project_refresh(self):
        self.project.time_shifting = self.config_dict['time_shifting']
        self.project.load_project_txt()
        self.project.extract_series()
        self.project.csp(test_range=self.config_dict['csp']['test_range'],
                         interval=self.config_dict['csp']['interval'],
                         threshold=self.config_dict['csp']['threshold'])
        self.ui_update()

    def help(self):
        pass

    def info(self):
        pass

    def closeEvent(self, event):
        if self.project.need_save:
            close = QMessageBox.question(self, "QUIT", "This project is not saved. Are you sure want to stop process?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                         QMessageBox.StandardButton.No)
            if close == QMessageBox.StandardButton.Yes:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def blocks(self, switch: bool):
        if switch:
            self.pre_pb.blockSignals(True)
            self.next_pb.blockSignals(True)
            self.qcb_rid.blockSignals(True)
            self.qcb_txt.blockSignals(True)
            self.qcb_status.blockSignals(True)
            self.qcb_mode.blockSignals(True)
        else:
            self.pre_pb.blockSignals(False)
            self.next_pb.blockSignals(False)
            self.qcb_rid.blockSignals(False)
            self.qcb_txt.blockSignals(False)
            self.qcb_status.blockSignals(False)
            self.qcb_mode.blockSignals(False)

    def act_pre_pb(self):
        if self.project is not None and not self.project.bad:
            self.blocks(True)
            rid_id0 = self.project.controller.rid_id
            self.project.controller.rid_step(False)
            if rid_id0 != self.project.controller.rid_id:
                self.project.extract_series()
                self.project.csp(test_range=self.config_dict['csp']['test_range'],
                                 interval=self.config_dict['csp']['interval'],
                                 threshold=self.config_dict['csp']['threshold'])
                self.ui_update()
            self.blocks(False)

    def act_next_pb(self):
        if self.project is not None and not self.project.bad:
            self.blocks(True)
            rid_id0 = self.project.controller.rid_id
            self.project.controller.rid_step(True)
            if rid_id0 != self.project.controller.rid_id:
                self.project.extract_series()
                self.project.csp(test_range=self.config_dict['csp']['test_range'],
                                 interval=self.config_dict['csp']['interval'],
                                 threshold=self.config_dict['csp']['threshold'])
                self.ui_update()
            self.blocks(False)

    def tip_act_qcb_rid(self):
        if self.project.need_submit:
            self.submit_save.refresh(submit_tip=True, func=self.act_qcb_rid)
            self.submit_save.show()
        else:
            self.act_qcb_rid()

    def act_qcb_rid(self):
        if self.project is not None and not self.project.bad:
            self.blocks(True)
            self.project.controller.rid_jump(self.qcb_rid.currentIndex())

            self.project.extract_series()
            self.project.csp(test_range=self.config_dict['csp']['test_range'],
                             interval=self.config_dict['csp']['interval'],
                             threshold=self.config_dict['csp']['threshold'])
            self.ui_update()
            self.blocks(False)

    def tip_act_qcb_txt(self):
        if self.project.need_submit:
            self.submit_save.refresh(submit_tip=True, func=self.act_qcb_txt)
            self.submit_save.show()
        else:
            self.act_qcb_txt()

    def act_qcb_txt(self):
        if self.project is not None and not self.project.bad:
            self.blocks(True)
            self.project.controller.txt_jump(self.qcb_txt.currentIndex())

            self.project.extract_series()
            if self.project.rid.shape[0] > 0:
                self.project.csp(test_range=self.config_dict['csp']['test_range'],
                                 interval=self.config_dict['csp']['interval'],
                                 threshold=self.config_dict['csp']['threshold'])
            self.ui_update()
            self.blocks(False)

    def act_pb_status(self):
        if self.project is not None and not self.project.bad:
            current_status = self.qcb_status.currentIndex()
            self.default_status = current_status
            self.config_dict['multi_mode']['default_status'] = current_status
            self.config.renew()
            for unit_widget in self.dp_widget.plot_list:
                unit_widget.qcb_period.setCurrentIndex(current_status)

    def act_pb_mode(self):
        if self.project is not None and not self.project.bad:
            self.blocks(True)
            current_mode = self.qcb_mode.currentIndex()
            self.config_dict['multi_mode']['show_cycle'] = current_mode
            self.config.renew()
            if self.show_cycle != current_mode:
                self.show_cycle = current_mode
                self.update_dp()
            self.blocks(False)

    def act_submit_pb(self):
        if self.project is not None and not self.project.bad:
            self.blocks(True)
            self.project.write_info(write_select=True, empty_select=False)
            self.project.need_submit = False
            self.project.controller.rid_step(True)

            self.project.extract_series()
            self.project.csp(test_range=self.config_dict['csp']['test_range'],
                             interval=self.config_dict['csp']['interval'],
                             threshold=self.config_dict['csp']['threshold'])
            self.ui_update(write_select=True)
            self.blocks(False)


class NestMulPlot(QWidget):
    def __init__(self, parent: MainWindowENMul, nrow: int = 4, ncol: int = 5, *args, **kwargs):
        self.parent = parent

        QWidget.__init__(self, *args, **kwargs)
        self.layout = QGridLayout()
        self.scroll = QScrollArea()
        self.plot_list = []
        self.total = int(nrow * ncol)
        self.fill_num = 0
        for p_id in range(self.total):
            dp_widget = WidgetPlotUnit(PyQtGraphDP(parent=parent, plot_nrows=13), plot_id=p_id,
                                       detail_win=self.parent.detail_info,
                                       adjust_win=self.parent.adjust_win)
            self.plot_list.append(dp_widget)
            self.layout.addWidget(dp_widget, p_id // ncol, p_id % ncol, 1, 1)
        self.scroll.setLayout(self.layout)
        self.scroll.setWidgetResizable(False)
        self.setLayout(self.layout)

    def plot(self, cycles: list or float or int, chi2_cycles: list, loco_series: list, bin_length: int,
             periodic_patterns: list or bool or np.nan or None = None, normalize: bool = True):
        if type(cycles) is list:
            if len(cycles) > 1:
                plot_num = min((len(cycles), len(loco_series)))
                if type(periodic_patterns) is not list and periodic_patterns is not None:
                    periodic_patterns = [periodic_patterns for _ in range(plot_num)]
                self.clear(plot_num)
                for p_id in range(self.total):
                    current_plot = self.plot_list[p_id]
                    cycle_linedit = current_plot.cycle_linedit
                    qcb_period = current_plot.qcb_period
                    if p_id < plot_num:
                        a_series = np.array(loco_series[p_id])
                        if normalize:
                            series_max = np.max(a_series, axis=None)
                            if series_max > 0:
                                a_series = np.round(a_series / series_max * 100, 1)
                        current_plot.canvas.double_plot(cycle=cycles[p_id], loco_series=a_series,
                                                        bin_length=bin_length)
                        cycle_linedit.setPlaceholderText(f"P{chi2_cycles[p_id]}|{cycles[p_id]} "
                                                         f"{int(a_series.shape[0] // 1440)}DD")
                        if periodic_patterns is not None:
                            set_status = periodic_patterns[p_id]
                            qcb_period.setCurrentIndex(2 if np.isnan(set_status) else (0 if set_status else 1))
                        else:
                            qcb_period.setCurrentIndex(self.parent.qcb_status.currentIndex())
                    else:
                        cycle_linedit.setPlaceholderText('')
                        current_plot.canvas.null_fig()
            else:
                plot_num = len(loco_series)
                if type(periodic_patterns) is not list and periodic_patterns is not None:
                    periodic_patterns = [periodic_patterns for _ in range(plot_num)]
                cycle = cycles[0]
                self.clear(plot_num)
                for p_id in range(self.total):
                    current_plot = self.plot_list[p_id]
                    cycle_linedit = current_plot.cycle_linedit
                    qcb_period = current_plot.qcb_period
                    if p_id < plot_num:
                        a_series = np.array(loco_series[p_id])
                        if normalize:
                            series_max = np.max(a_series, axis=None)
                            if series_max > 0:
                                a_series = np.round(a_series / series_max * 100, 1)
                        current_plot.canvas.double_plot(cycle=cycle, loco_series=a_series,
                                                        bin_length=bin_length)
                        cycle_linedit.setPlaceholderText(f"P{chi2_cycles[p_id]}|{cycle} "
                                                         f"{int(a_series.shape[0] // 1440)}DD")
                        if periodic_patterns is not None:
                            set_status = periodic_patterns[p_id]
                            qcb_period.setCurrentIndex(2 if np.isnan(set_status) else (0 if set_status else 1))
                        else:
                            qcb_period.setCurrentIndex(self.parent.qcb_status.currentIndex())
                    else:
                        cycle_linedit.setPlaceholderText('')
                        current_plot.canvas.null_fig()
        else:
            plot_num = len(loco_series)
            if type(periodic_patterns) is not list and periodic_patterns is not None:
                periodic_patterns = [periodic_patterns for _ in range(plot_num)]
            cycle = cycles
            self.clear(plot_num)
            for p_id in range(self.total):
                current_plot = self.plot_list[p_id]
                cycle_linedit = current_plot.cycle_linedit
                qcb_period = current_plot.qcb_period
                if p_id < plot_num:
                    a_series = np.array(loco_series[p_id])
                    if normalize:
                        series_max = np.max(a_series, axis=None)
                        if series_max > 0:
                            a_series = np.round(a_series / series_max * 100, 1)
                    current_plot.canvas.double_plot(cycle=cycle, loco_series=a_series,
                                                    bin_length=bin_length)
                    cycle_linedit.setPlaceholderText(f"P{chi2_cycles[p_id]}|{cycle} "
                                                     f"{int(a_series.shape[0] // 1440)}DD")
                    if periodic_patterns is not None:
                        set_status = periodic_patterns[p_id]
                        qcb_period.setCurrentIndex(2 if np.isnan(set_status) else (0 if set_status else 1))
                    else:
                        qcb_period.setCurrentIndex(self.parent.qcb_status.currentIndex())
                else:
                    cycle_linedit.setPlaceholderText('')
                    current_plot.canvas.null_fig()

    def plot_one(self, unit_id: int, cycle: float or int, chi2_cycle: float or int, loco_series: np.array,
                 bin_length: int, periodic_pattern: bool, normalize: bool = True):
        p_id = unit_id
        current_plot = self.plot_list[p_id]
        cycle_linedit = current_plot.cycle_linedit

        a_series = loco_series
        if normalize:
            series_max = np.max(a_series, axis=None)
            if series_max > 0:
                a_series = np.round(a_series / series_max * 100, 1)
        current_plot.canvas.double_plot(cycle=cycle, loco_series=a_series,
                                        bin_length=bin_length)
        cycle_linedit.setPlaceholderText(f"P{chi2_cycle}|{cycle} "
                                         f"{int(a_series.shape[0] // 1440)}DD")
        current_plot.qcb_period.setCurrentIndex(0 if periodic_pattern else 1)

    def clear(self, fill_num: int or None = None):
        if fill_num is not None:
            self.fill_num = fill_num
        for p_id in range(self.total):
            current_plot = self.plot_list[p_id]
            if p_id >= self.fill_num:
                current_plot.canvas.null_fig()

    def check_periodic(self):
        check_results = []
        for p_id in range(self.fill_num):
            current_plot = self.plot_list[p_id]
            check_results.append(current_plot.check())
        return check_results

    def check_cycles(self):
        def cycle(x): return float(x.split(" ")[0].split("|")[-1])

        check_results = []
        for p_id in range(self.fill_num):
            current_plot = self.plot_list[p_id]
            check_results.append(cycle(current_plot.cycle_linedit.placeholderText()))
        return check_results


class ControllerGroup:
    def __init__(self, txt_menu: pd.DataFrame, group_rid_num: int = 20):
        self.txt_menu = txt_menu
        self.group_rid_num = group_rid_num
        txt_num = txt_menu.shape[0]
        if txt_num == 0:
            raise Exception(f'No txt file. Empty project.')
        else:
            self.txt_range = tuple(range(0, txt_menu.shape[0], 1))
        self.rid_tuple = tuple(txt_menu.iloc[0, 1].split(', '))
        if len(self.rid_tuple) > 0:
            if len(self.rid_tuple) % group_rid_num == 0:
                self.rid_range = tuple(range(0, int(len(self.rid_tuple) // group_rid_num), 1))
            else:
                self.rid_range = tuple(range(0, int(len(self.rid_tuple) // group_rid_num + 1), 1))
        self.txt_id = self.txt_range[0]
        self.rid_id = self.rid_range[0]

    def renew_rid(self):
        self.rid_tuple = tuple(self.txt_menu.iloc[self.txt_id, 1].split(', '))
        if len(self.rid_tuple) > 0:
            self.rid_range = tuple(range(0, int(len(self.rid_tuple) // self.group_rid_num + 1), 1))
        self.rid_id = self.rid_range[0]

    def txt_step(self, next_one: bool):
        if next_one:
            self.txt_id = self.txt_id + 1
        else:
            self.txt_id = self.txt_id - 1
        if self.txt_id > max(self.txt_range):
            self.txt_id = max(self.txt_range)
        elif self.txt_id < min(self.txt_range):
            self.txt_id = min(self.txt_range)
        self.renew_rid()
        return self.txt_id, self.rid_tuple[self.rid_id]

    def txt_jump(self, loc: int):
        self.txt_id = loc
        if self.txt_id > max(self.txt_range):
            self.txt_id = max(self.txt_range)
        elif self.txt_id < min(self.txt_range):
            self.txt_id = min(self.txt_range)
        self.renew_rid()
        return self.txt_id, self.rid_tuple[self.rid_id]

    def rid_step(self, next_one: bool):
        if next_one:
            self.rid_id = self.rid_id + 1
        else:
            self.rid_id = self.rid_id - 1
        if self.rid_id > max(self.rid_range):
            self.rid_id = max(self.rid_range)
        elif self.rid_id < min(self.rid_range):
            self.rid_id = min(self.rid_range)
        return self.txt_id, self.rid_tuple[self.rid_id]

    def rid_jump(self, loc: int):
        self.rid_id = loc
        if self.rid_id > max(self.rid_range):
            self.rid_id = max(self.rid_range)
        elif self.rid_id < min(self.rid_range):
            self.rid_id = min(self.rid_range)
        return self.txt_id, self.rid_tuple[self.rid_id]

    def check(self):
        if (self.rid_id + 1) * self.group_rid_num > len(self.rid_tuple):
            output_rid = self.rid_tuple[self.rid_id * self.group_rid_num:]
        else:
            output_rid = self.rid_tuple[self.rid_id * self.group_rid_num: (self.rid_id + 1) * self.group_rid_num]
        rid = np.array(output_rid).astype(int) if output_rid[0] != "" else np.array([])
        return self.rid_id, self.txt_id, rid, \
            self.txt_menu.loc[self.txt_menu.index[self.txt_id], "file"]

    def check_list(self):
        return (list(self.rid_range), list(self.rid_tuple),
                list(self.txt_menu.loc[self.txt_menu.iloc[:, 0].notna(), 'file'].astype(str)))


def period_decimal_offset(array: np.ndarray, test_period: float):
    """
    Delete values should be omitted in the calculation of chi-square periodogram, while the test period (test_period) is
    not an integer. This function is wrote according to the paper (Sokolove PG, Bushell WN. The chi square periodogram:
    Its utility for analysis of circadian rhythms. Journal of Theoretical Biology. 1978;72(1):131-160). This function
    returns array without omitted values and its actual test period in the subsequent calculation.
    :param array: original array
    :param test_period: specific test period
    :return: [array without omitted values], [actual test period of the returned array]
    """
    test_period_int = int(test_period)
    period_decimal = test_period - test_period_int
    if period_decimal == 0:  # no need to omit any values
        return array, test_period_int

    omit_period_num = 1 // period_decimal
    omit_value_num = omit_period_num * test_period_int
    if array.shape[0] > test_period_int + 1:
        delete_index = np.arange(test_period_int, array.shape[0], omit_value_num)
    else:
        delete_index = np.array([test_period_int])

    # adjust delete_index
    delete_index += np.arange(1, delete_index.shape[0] + 1)
    delete_index = delete_index.astype(int)[delete_index < array.shape[0]]
    array_omit = np.delete(array, delete_index)
    return array_omit, test_period_int  # array without omitted values, actual test period of the returned array


def array_test_period(array: np.ndarray, test_period: int | float, bin_len: int | None = None):
    """
    Generate array for subsequent calculation of chi-square periodogram, which may be undergone bin process.
    :param array: original array
    :param test_period: original test period
    :param bin_len: the length of bin in bin process. If bin_len is None or 1, the bin process will be ignored.
    :return: array
    """
    if type(test_period) is np.float64:
        array, test_period = period_decimal_offset(array, test_period)

    if bin_len is not None:
        assert  bin_len >= 1, f"The param bin_len must be a integer >= 1, its current value is {bin_len}."

    if array.shape[0] % test_period > 0:
        array_clip = array[:-(array.shape[0] % test_period)].reshape((array.shape[0] // test_period, test_period))
    else:
        array_clip = array.reshape((array.shape[0] // test_period, test_period))
    if bin_len is not None:
        if bin_len > 1:
            array_bin = np.apply_along_axis(func1d=bin_series, axis=-1, arr=array_clip, bin_length=bin_len)
        else:
            array_bin = array_clip
    else:
        array_bin = array_clip

    return array_bin


def array_csp(array: np.ndarray, threshold: float):
    # calculate Qp
    k = array.shape[0]
    n = array.shape[0] * array.shape[1]
    x_mean = np.mean(array, axis=None)
    qp_num = k * np.sum((np.mean(array, axis=0) - x_mean) ** 2)
    qp_deno = np.sum((array.flatten() - x_mean) ** 2) / n
    if qp_deno != 0:
        qp = qp_num / qp_deno
    else:
        return np.nan, np.nan, np.nan
    # calculate P value (1 - cdf)
    degree_f = array.shape[1] - 1
    p_value = chi2.sf(x=qp, df=degree_f)
    power_col = qp - chi2.isf(q=threshold, df=degree_f)
    if p_value != 0:
        return qp, - np.log10(p_value), power_col
    else:
        return qp, np.inf, power_col


def csp(data: np.ndarray, bin_len: int | None, bin_before_reshape: bool = False, test_range: list | tuple = (18, 32),
        interval: int | float = 0.1, threshold: float = 0.05, test_unit: timedelta = timedelta(hours=1),
        data_time_resolution: timedelta = timedelta(minutes=1)):
    if bin_len is not None and bin_before_reshape:
        data = bin_series(data, bin_len)
        data_time_resolution = data_time_resolution * bin_len

    interval = round(interval, 1)
    if interval == 0:
        interval = 0.2
    test_cycles = np.arange(test_range[0], test_range[1] + 1e-6, interval).round(1)
    if bin_before_reshape:
        test_trans_cycles = (test_cycles * (test_unit / data_time_resolution) /
                            (bin_len if bin_len is not None else 1)).round(1)
    else:
        test_trans_cycles = (test_cycles * (test_unit / data_time_resolution)).round(1)
    all_results = []
    for cyc_id in range(test_cycles.shape[0]):
        trans_cyc, test_cyc = test_trans_cycles[cyc_id], test_cycles[cyc_id]
        if bin_before_reshape:
            test_array = array_test_period(data, trans_cyc)
        else:
            test_array = array_test_period(data, trans_cyc, bin_len)
        qp_value, p_value, power_col = array_csp(test_array, threshold)
        all_results.append([test_cyc, qp_value, p_value, power_col])
    return pd.DataFrame(all_results, columns=['cycle', 'Qp', 'P (-log10)', 'chi2 power'])


class ProjectGroup:
    def __init__(self, parent: MainWindowENMul, time_shifting: int, directory_name: str or None = None,
                 current_dir: str or None = None,
                 xlsx_name: str = 'metadata.xlsx', sheet_name: str = 'metadata', info_cols_num: int = 9):
        self.parent = parent
        # if label records changed / saved
        self.need_submit, self.need_save = False, False

        if directory_name is None:
            new_directory_name = QFileDialog.getExistingDirectory(None, 'Select directory of data')
        else:
            new_directory_name = directory_name
        if new_directory_name is None or len(new_directory_name) == 0:
            self.bad = True
            self.if_replace = True

            self.info_cols_num = info_cols_num
            self.time_shifting = time_shifting
            self.directory_name = new_directory_name
        elif new_directory_name == current_dir:
            self.bad = False
            self.if_replace = False
            self.directory_name = new_directory_name
        else:
            self.bad = False
            self.if_replace = True

            self.info_cols_num = info_cols_num
            self.time_shifting = time_shifting
            self.directory_name = new_directory_name
            try:
                self.sum_gt_eg, self.df_metadata = ge_summary_gt(folder_path=self.directory_name, parent=parent,
                                                                 xlsx_name=xlsx_name, sheet_name=sheet_name)
            except Exception as ex:
                QMessageBox.critical(parent, 'Error: prepare for data', str(ex),
                                     buttons=QMessageBox.StandardButton.Ok, defaultButton=QMessageBox.StandardButton.Ok)
                raise ex
            txt_menu = txt_table_2(df_meta=self.df_metadata, ignore_dead=False)
            self.txt_menu = txt_menu.loc[txt_menu.iloc[:, 0].notna(), :]
            try:
                self.controller = ControllerGroup(txt_menu=txt_menu)
            except Exception as ex:
                QMessageBox.critical(parent, 'Error: empty project', str(ex),
                                     buttons=QMessageBox.StandardButton.Ok, defaultButton=QMessageBox.StandardButton.Ok)
                raise ex
            if not os.path.exists(f"{self.directory_name}/cycledata.csv"):
                # create a new info table
                info_table_left = self.df_metadata.loc[:, "file":'LD_days']
                info_table_right = pd.DataFrame(index=info_table_left.index,
                                                columns=['periodic_pattern', 'chi2_power', 'chi2_cycle', 'max_Qp',
                                                         'P_value',
                                                         'select_cycle', 'select_Qp', 'select_P'])
                self.info_table = pd.concat([info_table_left, info_table_right], axis=1, ignore_index=False)
            else:
                self.info_table = pd.read_csv(f"{self.directory_name}/cycledata.csv", index_col=[0])
            if "segment" not in self.info_table.columns:
                self.info_table.insert(value=np.nan, loc=self.info_table.shape[1], column="segment")
            self.rid_id, self.txt_id, self.rid, self.txt_name = self.controller.check()
            self.rid_group, self.rid_list, self.txt_name_list = self.controller.check_list()
            self.txt_list = []
            self.rid_series = []
            self.csp_df = pd.DataFrame([])
            self.chi2_cycles = []
            self.chi2_periodicity = []
            self.csp_df_list = []

    def load_project_txt(self):
        self.txt_list = []
        for txt_index in self.txt_menu.index:
            txt_series = self.txt_menu.loc[txt_index, :]
            if len(txt_series.loc["region_id"]) > 0:
                df_txt = txt_extract_2(df_row=txt_series, txt_dir=self.directory_name,
                                       time_shifting_d=self.time_shifting, keep_left=True, dd_start=True)
            else:
                df_txt = pd.DataFrame([])
            self.txt_list.append(df_txt)

    def extract_series(self):
        self.rid_series = []
        self.rid_id, self.txt_id, self.rid, self.txt_name = self.controller.check()
        df_txt = self.txt_list[self.txt_id]
        days_series = df_txt.shape[0] // 1440
        days_series = self.time_shifting if days_series > self.time_shifting else days_series
        df_txt = df_txt.iloc[:self.time_shifting * 1440, :]
        for a_rid in self.rid:
            a_series = df_txt.loc[:, a_rid + self.info_cols_num].to_numpy().astype(int)
            rid_series = a_series[:days_series * 1440]
            self.rid_series.append(rid_series)

    def csp(self, test_range: tuple | list, interval: float | int, threshold: float):
        csp_power = []
        self.csp_df = []
        self.csp_df_list = []
        for a_series in self.rid_series:
            csp_df = csp(data=a_series, test_range=test_range, interval=interval, threshold=threshold, bin_len=6,
                         bin_before_reshape=False)
            self.csp_df_list.append(csp_df)
            csp_power.append(csp_df.loc[csp_df.loc[:, 'chi2 power'] > 0, 'chi2 power'].sum()
                             / csp_df.loc[:, 'Qp'].sum())
            self.csp_df.append(csp_df.iloc[csp_df.loc[:, 'Qp'].to_numpy().argmax(), :])
        self.csp_df = pd.concat(self.csp_df, axis=1).T.reset_index(drop=True)
        self.csp_df.loc[:, 'chi2 power'] = csp_power

    def write_info_df(self, txt_name: str, rid: int, input_dict: dict):
        for col, value in input_dict.items():
            self.info_table.loc[(self.info_table.loc[:, 'file'] == txt_name) & (
                    self.info_table.loc[:, 'region_id'] == int(rid)), col] = (
                value)

    def write_info(self, write_select: bool, empty_select: bool):
        periodic_pattern = self.parent.dp_widget.check_periodic()
        df_csp = self.csp_df

        select_cycles = self.parent.dp_widget.check_cycles()
        for row_id in range(self.rid.shape[0]):
            row_result = df_csp.iloc[row_id, :]
            if len(periodic_pattern) == 0:
                periodic_status = np.nan
            else:
                periodic_status = periodic_pattern[row_id]
            param_dict = {
                'periodic_pattern': periodic_status,
                'chi2_power': row_result.loc['chi2 power'],
                'chi2_cycle': row_result.loc['cycle'],
                'max_Qp': row_result.loc['Qp'],
                'P_value': row_result.loc['P (-log10)']
            }
            if write_select:
                if not empty_select:
                    rid_csp = self.csp_df_list[row_id]
                    select_result = rid_csp.loc[rid_csp.loc[:, "cycle"] == select_cycles[row_id], :].iloc[0]
                    param_dict['select_cycle'] = select_result.loc["cycle"]
                    param_dict['select_Qp'] = select_result.loc["Qp"]
                    param_dict['select_P'] = select_result.loc["P (-log10)"]
                else:
                    param_dict['select_cycle'] = ""
                    param_dict['select_Qp'] = ""
                    param_dict['select_P'] = ""
            self.write_info_df(txt_name=self.txt_name, rid=int(self.rid[row_id]), input_dict=param_dict)

    def pred_cycle(self):
        chi2_cycles = self.csp_df.loc[:, 'cycle'].to_numpy()
        self.chi2_cycles = list(chi2_cycles)
        return self.chi2_cycles

    def pred_period(self):
        chi2_p = self.csp_df.loc[:, "P (-log10)"].to_numpy()
        self.chi2_periodicity = list(np.array(chi2_p) > -np.log10(self.parent.config_dict["csp"]["threshold"]))
        return self.chi2_periodicity

    def show_info(self):
        info_table = self.info_table
        df_t_widget = info_table.loc[(info_table.loc[:, 'file'] == self.txt_name) & (
            info_table.loc[:, 'region_id'].isin(self.rid)), :]
        df_left, df_right = (df_t_widget.loc[:, :'LD_days'],
                             df_t_widget.loc[:, 'periodic_pattern':"segment"])
        return df_left, df_right

    def save_info(self, save_path: str):
        self.info_table.to_csv(save_path)

    def detailed_info(self, unit_id: int):
        txt_name = self.txt_name_list[self.txt_id]
        rid = self.rid[unit_id]
        df_rid = self.info_table.loc[(self.info_table.loc[:, 'file'] == txt_name) &
                                     (self.info_table.loc[:, 'region_id'] == rid), :]
        geno, exp, start, ld = df_rid.iloc[0].loc[['genotype', 'experiment_group', 'start_datetime', 'LD_days']]
        time_shifting = self.time_shifting
        if 'periodic_pattern' in df_rid.columns:
            rhythm_status = df_rid.iloc[0].loc['periodic_pattern']
            if np.isnan(rhythm_status):
                rhythm_status = 'Unknown'
            elif rhythm_status:
                rhythm_status = 'Yes'
            elif not rhythm_status:
                rhythm_status = 'No'
        else:
            rhythm_status = 'No data'

        array_series = self.rid_series[unit_id]
        pred_cycle = self.chi2_cycles[unit_id]
        row_length = int(pred_cycle * 60)
        if array_series.shape[0] % row_length != 0:
            array_series_pad = np.concatenate(
                [array_series, np.repeat(np.nan,
                                         int((array_series.shape[0] // row_length + 1) * row_length -
                                             array_series.shape[0]))], axis=None)
        else:
            array_series_pad = array_series
        df_series = pd.DataFrame(array_series_pad.reshape([array_series_pad.shape[0] // row_length, row_length]))

        bin_min = self.parent.config_dict['double_plot']['bin_length']
        array_series_bin = np.sum(array_series[:array_series.shape[0] // bin_min * bin_min].
                                  reshape([array_series.shape[0] // bin_min, bin_min]), axis=-1)
        row_length_bin = int(pred_cycle * 60 / bin_min)
        df_series_bin = pd.DataFrame(array_series_bin[: array_series_bin.shape[0] // row_length_bin * row_length_bin].
                                     reshape([(array_series_bin.shape[0] // row_length_bin), row_length_bin]))
        return [txt_name, rid, geno, exp, rhythm_status, ld, time_shifting, start], df_series, df_series_bin


class DualLineEdit(QWidget):
    def __init__(self):
        super(DualLineEdit, self).__init__()
        layout0 = QHBoxLayout()
        self.le_1 = QLineEdit()
        self.le_2 = QLineEdit()
        layout0.addWidget(self.le_1)
        layout0.addWidget(QLabel(' ~ '))
        layout0.addWidget(self.le_2)
        self.setLayout(layout0)


class DualCBRange(QWidget):
    def __init__(self, items1: list, items2: list, default_values=(18., 32.)):
        super(DualCBRange, self).__init__()
        self.items1, self.items2 = items1, items2
        self.default_values = default_values

        layout0 = QHBoxLayout()
        self.cb_1 = QComboBox()
        self.cb_2 = QComboBox()
        self.cb_1.addItems(items1)
        self.cb_2.addItems(items2)
        layout0.addWidget(self.cb_1)
        layout0.addWidget(QLabel(' ~ '))
        layout0.addWidget(self.cb_2)
        self.setLayout(layout0)

    def check(self):
        cb1_value = int(self.items1[self.cb_1.currentIndex()])
        cb2_value = int(self.items2[self.cb_2.currentIndex()])
        if cb1_value >= cb2_value:
            cb1_value, cb2_value = self.default_values
            QMessageBox.warning(
                self,
                "Invalid cycle range",
                f"The selected range is invalid. Using the default {self.default_values[0]}-{self.default_values[1]}.",
            )
        return cb1_value, cb2_value


def find_index(x, value, default):
    for index, choice in enumerate(x):
        if str(choice) == str(value):
            return index
    return default


class Chi2Config(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(Chi2Config, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent

        self.layout0 = QVBoxLayout()
        self.layout00 = QFormLayout()
        self.layout01 = QHBoxLayout()
        self.layout0.addLayout(self.layout00)
        self.layout0.addLayout(self.layout01)

        self.csp_default = self.parent.config.csp_config
        cycle_items = [str(i) for i in range(1, 49, 1)]
        interval_items, threshold_items = ['0.1', '0.2', '0.5', '1.0'], ['0.05', '0.01', '0.001', '0.0001']
        self.cycles, self.intervals, self.thresholds = ([int(i) for i in cycle_items],
                                                        [float(i) for i in interval_items],
                                                        [float(i) for i in threshold_items])
        self.cbr_test_range = DualCBRange(items1=cycle_items, items2=cycle_items, default_values=(18, 32))
        self.qcb_interval = QComboBox()
        self.qcb_interval.addItems(interval_items)
        self.qcb_threshold = QComboBox()
        self.qcb_threshold.addItems(threshold_items)
        self.pb_default, self.pb_submit = QPushButton("To default"), QPushButton("Submit")

        self.layout00.addRow(QLabel("Test range"), self.cbr_test_range)
        self.layout00.addRow(QLabel("Interval"), self.qcb_interval)
        self.layout00.addRow(QLabel("P threshold"), self.qcb_threshold)
        self.layout01.addWidget(self.pb_default)
        self.layout01.addWidget(self.pb_submit)

        self.setLayout(self.layout0)
        self.pb_default.clicked.connect(self.to_default)
        self.pb_submit.clicked.connect(self.submit)

        self.setWindowTitle("Chi2 setup")
        self.init_setup()

    def to_default(self):
        self.close()
        self.parent.config.to_default(part='csp')
        self.parent.config.renew()

    def submit(self):
        self.close()
        test_range = self.cbr_test_range.check()
        interval = self.intervals[self.qcb_interval.currentIndex()]
        threshold = self.thresholds[self.qcb_threshold.currentIndex()]
        self.parent.config_dict['csp']['test_range'] = test_range
        self.parent.config_dict['csp']['interval'] = interval
        self.parent.config_dict['csp']['threshold'] = threshold
        self.parent.config.renew()

    def init_setup(self):
        test_range = self.parent.config_dict['csp']['test_range']
        interval = self.parent.config_dict['csp']['interval']
        threshold = self.parent.config_dict['csp']['threshold']

        self.cbr_test_range.cb_1.setCurrentIndex(
            find_index(self.cycles, test_range[0], self.csp_default['test_range'][0]))
        self.cbr_test_range.cb_2.setCurrentIndex(
            find_index(self.cycles, test_range[1], self.csp_default['test_range'][1]))
        self.qcb_interval.setCurrentIndex(find_index(self.intervals, interval, self.csp_default['interval']))
        self.qcb_threshold.setCurrentIndex(find_index(self.thresholds, threshold, self.csp_default['threshold']))

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class DoublePlotConfig(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(DoublePlotConfig, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent

        self.layout0 = QVBoxLayout()
        self.layout00 = QFormLayout()
        self.layout01 = QHBoxLayout()
        self.layout0.addLayout(self.layout00)
        self.layout0.addLayout(self.layout01)

        self.dp_default = self.parent.config.double_plot_config
        self.bin_linedit = QLineEdit()
        self.pb_default, self.pb_submit = QPushButton("To default"), QPushButton("Submit and Plot")

        self.layout00.addRow(QLabel("Bin (min)"), self.bin_linedit)
        self.layout01.addWidget(self.pb_default)
        self.layout01.addWidget(self.pb_submit)

        self.setLayout(self.layout0)
        self.pb_default.clicked.connect(self.to_default)
        self.pb_submit.clicked.connect(self.submit)

        self.setWindowTitle("Double plot setup")
        self.init_setup()

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def to_default(self):
        self.close()
        self.parent.config.to_default(part='double_plot')
        self.parent.config.renew()

    def submit(self):
        self.close()
        bin_length = self.bin_linedit.text()
        try:
            if len(bin_length) != 0:
                bin_length = int(bin_length)
            else:
                bin_length = self.dp_default['bin_length']
        except:
            bin_length = self.dp_default['bin_length']
        self.parent.config_dict['double_plot']['bin_length'] = bin_length
        self.parent.config.renew()
        self.parent.update_dp()

    def init_setup(self):
        bin_length = self.dp_default['bin_length']

        self.bin_linedit.setPlaceholderText(str(bin_length))

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class ProjectSetup(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(ProjectSetup, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent

        self.layout0 = QVBoxLayout()
        self.layout00 = QFormLayout()
        self.layout01 = QHBoxLayout()
        self.layout0.addLayout(self.layout00)
        self.layout0.addLayout(self.layout01)

        self.all_default = self.parent.config.default_config
        self.time_shifting_linedit = QLineEdit()
        self.xlsx_linedit = QLineEdit()
        self.sheet_linedit = QLineEdit()
        self.qcb_language = QComboBox()
        self.languages = ['English', 'Chinese']
        self.qcb_language.addItems(self.languages)
        self.pb_default, self.pb_submit = QPushButton("To default"), QPushButton("Submit")

        self.layout00.addRow(QLabel("Time shifting (day)"), self.time_shifting_linedit)
        self.layout00.addRow(QLabel("Xlsx name"), self.xlsx_linedit)
        self.layout00.addRow(QLabel("Sheet name"), self.sheet_linedit)
        self.layout00.addRow(QLabel("Language"), self.qcb_language)
        self.layout01.addWidget(self.pb_default)
        self.layout01.addWidget(self.pb_submit)

        self.setLayout(self.layout0)
        self.pb_default.clicked.connect(self.to_default)
        self.pb_submit.clicked.connect(self.submit)

        self.setWindowTitle("Project setup")
        self.init_setup()

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def to_default(self):
        self.close()
        self.parent.config.to_default(part='others')
        self.parent.config.renew()

    def submit(self):
        self.close()
        time_shifting = self.time_shifting_linedit.text()
        xlsx_name = self.xlsx_linedit.text()
        sheet_name = self.sheet_linedit.text()
        language = self.languages[self.qcb_language.currentIndex()]
        try:
            time_shifting = int(time_shifting)
        except:
            time_shifting = self.all_default['time_shifting']

        self.parent.config_dict['time_shifting'] = time_shifting
        if len(xlsx_name) != 0:
            self.parent.config_dict['xlsx_name'] = xlsx_name
        if len(sheet_name) != 0:
            self.parent.config_dict['sheet_name'] = sheet_name
        self.parent.config_dict['language'] = language
        self.parent.config.renew()

    def init_setup(self):
        self.all_default = self.parent.config_dict
        self.time_shifting_linedit.setPlaceholderText(str(self.all_default['time_shifting']))
        self.xlsx_linedit.setPlaceholderText(str(self.all_default['xlsx_name']))
        self.sheet_linedit.setPlaceholderText(str(self.all_default['sheet_name']))
        self.qcb_language.setCurrentIndex(find_index(self.languages, self.all_default['language'], 0))

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class RefreshWin(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(RefreshWin, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent

        self.layout0 = QVBoxLayout()
        self.layout00 = QFormLayout()
        self.layout01 = QHBoxLayout()

        self.layout0.addWidget(QLabel("Are you sure to refresh project?"), Qt.AlignmentFlag.AlignCenter)
        self.tip_label = QLabel("")
        self.layout0.addWidget(self.tip_label, Qt.AlignmentFlag.AlignCenter)
        self.layout0.addLayout(self.layout00)
        self.layout0.addLayout(self.layout01)

        self.current_dir_linedit = QLineEdit()
        self.target_dir_linedit = QLineEdit()
        self.pb_ok, self.pb_cancel = QPushButton('Ok'), QPushButton('Cancel')

        self.layout00.addRow(QLabel('Current directory'), self.current_dir_linedit)
        self.layout00.addRow(QLabel('Selected directory'), self.target_dir_linedit)
        self.layout01.addWidget(self.pb_ok)
        self.layout01.addWidget(self.pb_cancel)

        self.setWindowTitle("Project refresh")
        self.setLayout(self.layout0)

        self.pb_ok.clicked.connect(self.ok)
        self.pb_cancel.clicked.connect(self.cancel)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def refresh(self, current_dir, target_dir):
        self.current_dir_linedit.setPlaceholderText(current_dir)
        self.target_dir_linedit.setPlaceholderText(target_dir)
        if current_dir == target_dir:
            self.tip_label.setText("(Project path is not changed)")
        else:
            self.tip_label.setText("(You have selected a new project)")

    def ok(self):
        self.close()
        self.parent.project_refresh()

    def cancel(self):
        self.close()

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class SubmitSaveWin(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(SubmitSaveWin, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent
        self.func = None

        self.layout0 = QVBoxLayout()
        self.layout01 = QHBoxLayout()

        self.layout0.addWidget(QLabel("Are you sure to continue?"), Qt.AlignmentFlag.AlignCenter)
        self.tip_label = QLabel("")
        self.layout0.addWidget(self.tip_label, Qt.AlignmentFlag.AlignCenter)
        self.layout0.addLayout(self.layout01)

        self.pb_ok, self.pb_cancel = QPushButton('Ok'), QPushButton('Cancel')

        self.layout01.addWidget(self.pb_ok)
        self.layout01.addWidget(self.pb_cancel)

        self.setWindowTitle("Save warning")
        self.setLayout(self.layout0)

        self.pb_ok.clicked.connect(self.ok)
        self.pb_cancel.clicked.connect(self.cancel)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def refresh(self, submit_tip: bool, func):
        self.func = func
        if submit_tip:
            self.tip_label.setText("(Have not submitted)")
        else:
            self.tip_label.setText("(Have not saved)")

    def ok(self):
        self.close()
        self.func()

    def cancel(self):
        self.close()

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class DetailedInfo(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(DetailedInfo, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent

        self.layout0 = QHBoxLayout()
        self.layout00 = QFormLayout()
        self.layout01 = QVBoxLayout()
        self.layout0.addLayout(self.layout00)
        self.layout0.addLayout(self.layout01)

        self.txt = QLineEdit()
        self.rid = QLineEdit()
        self.geno_linedit = QLineEdit()
        self.exp_linedit = QLineEdit()
        self.status_linedit = QLineEdit()
        self.ld_linedit = QLineEdit()
        self.time_shifting_linedit = QLineEdit()
        self.start_date_linedit = QLineEdit()
        self.bin_linedit = QLineEdit()
        self.series_label = QLabel("Original series: < > cycles x < > values")
        self.series_table = pd.DataFrame(index=[], columns=[])
        self.series_tv = TableWidgetA(self.series_table)
        scroll0 = QScrollArea()
        scroll0.setWidget(self.series_tv)
        scroll0.setWidgetResizable(False)

        self.series_label_bin = QLabel("Bin series: < > cycles x < > bins")
        self.series_table_bin = pd.DataFrame(index=[], columns=[])
        self.series_tv_bin = TableWidgetA(self.series_table_bin)
        scroll1 = QScrollArea()
        scroll1.setWidget(self.series_tv_bin)
        scroll1.setWidgetResizable(False)

        self.layout00.addRow(QLabel("Txt name"), self.txt)
        self.layout00.addRow(QLabel("Region id"), self.rid)
        self.layout00.addRow(QLabel("Genotype"), self.geno_linedit)
        self.layout00.addRow(QLabel("Experiment group"), self.exp_linedit)
        self.layout00.addRow(QLabel("Rhythm status"), self.status_linedit)
        self.layout00.addRow(QLabel("LD days"), self.ld_linedit)
        self.layout00.addRow(QLabel("Time shifting (days)"), self.time_shifting_linedit)
        self.layout00.addRow(QLabel("Start datetime"), self.start_date_linedit)
        self.layout00.addRow(QLabel("Bin min"), self.bin_linedit)
        self.layout01.addWidget(self.series_label)
        self.layout01.addWidget(scroll0)
        self.layout01.addWidget(self.series_label_bin)
        self.layout01.addWidget(scroll1)

        self.setWindowTitle("Detailed info ( , )")
        self.setLayout(self.layout0)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def refresh(self, unit_id: int):
        info_list, df_series, df_series_bin = self.parent.project.detailed_info(unit_id)
        info_list = [str(i) for i in info_list]
        self.txt.setPlaceholderText(info_list[0])
        self.rid.setPlaceholderText(info_list[1])
        self.geno_linedit.setPlaceholderText(info_list[2])
        self.exp_linedit.setPlaceholderText(info_list[3])
        self.status_linedit.setPlaceholderText(info_list[4])
        self.ld_linedit.setPlaceholderText(info_list[5])
        self.time_shifting_linedit.setPlaceholderText(info_list[6])
        self.start_date_linedit.setPlaceholderText(info_list[7])
        self.bin_linedit.setPlaceholderText(str(self.parent.config_dict['double_plot']['bin_length']))
        self.series_table, self.series_table_bin = df_series, df_series_bin
        self.series_tv(self.series_table)
        self.series_tv_bin(self.series_table_bin)

        nrow, ncol = self.parent.nest_row, self.parent.nest_col
        unit_id = unit_id + 1
        if unit_id % ncol > 0:
            plot_x, plot_y = unit_id // ncol + 1, unit_id % ncol
        else:
            plot_x, plot_y = unit_id // ncol, ncol
        self.setWindowTitle(f"Detailed info ({plot_x} , {plot_y})")
        self.series_label.setText(f"Original series: <{df_series.shape[0]}> cycles x <{df_series.shape[1]}> values")
        self.series_label_bin.setText(f"Bin series: <{df_series_bin.shape[0]}> cycles x "
                                      f"<{df_series_bin.shape[1]}> bins")

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class AdjustWin(AnimatedWidget, QWidget):
    def __init__(self, parent: MainWindowENMul):
        super(AdjustWin, self).__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.parent = parent
        self.setGeometry(100, 100, 1280, 720)
        self.plot_nrows = 13

        self.double_plot = PyQtGraphDP(plot_nrows=self.plot_nrows, parent=self)
        self.periodogram = PyQtGraphQp()
        self.double_plot.setMinimumHeight(400)
        self.periodogram.setMinimumHeight(200)
        # double plot slider
        slider_max = int((self.parent.config_dict['csp']['test_range'][1] -
                          self.parent.config_dict['csp']['test_range'][0]) /
                         self.parent.config_dict['csp']['interval'])

        self.dp_slider = QSlider(Qt.Orientation.Horizontal)
        self.dp_slider.setMinimum(0)
        self.dp_slider.setMaximum(slider_max)
        self.dp_slider.setTickInterval(1)
        self.dp_slider.setTickPosition(QSlider.TickPosition.TicksBelow)

        layout0 = QGridLayout()
        layout00 = QGridLayout()
        layout01 = QFormLayout()
        layout0.addLayout(layout01, 0, 0, 1, 3)
        layout0.addLayout(layout00, 0, 4, 1, 1)

        self.np_pb = QPushButton('Non-periodic')
        self.p_pb = QPushButton('Periodic')

        layout00.addWidget(self.periodogram, 0, 0, 1, 1, Qt.AlignmentFlag.AlignTop)  # qp bar
        layout00.addWidget(self.double_plot, 1, 0, 1, 1, Qt.AlignmentFlag.AlignTop)  # double plot
        layout00.addWidget(self.dp_slider, 2, 0, 1, 1, Qt.AlignmentFlag.AlignTop)
        layout_submit = QGridLayout()
        layout_submit.addWidget(QLabel('Submit'), 0, 0, 1, 1, Qt.AlignmentFlag.AlignLeft)
        layout_submit.addWidget(self.np_pb, 0, 1, 1, 1, Qt.AlignmentFlag.AlignLeft)
        layout_submit.addWidget(self.p_pb, 0, 2, 1, 1, Qt.AlignmentFlag.AlignLeft)
        layout00.addLayout(layout_submit, 3, 0, 1, 1, Qt.AlignmentFlag.AlignBottom)

        self.g_linedit = QLineEdit('')
        self.eg_linedit = QLineEdit('')
        layout01.addRow(QLabel('Genotype'), self.g_linedit)  # genotype/experiment group of fly
        layout01.addRow(QLabel('Experiment group'), self.eg_linedit)
        self.txt_linedit = QLineEdit()
        self.rid_linedit = QLineEdit()
        layout01.addRow(QLabel('Txt name'), self.txt_linedit)  # txt in project
        layout01.addRow(QLabel('Region id'), self.rid_linedit)  # rid in txt
        self.mc_qcb = QComboBox()
        qcb_cycle_list = np.arange(self.parent.config_dict['csp']['test_range'][0],
                                   self.parent.config_dict['csp']['test_range'][1] + 1e-6,
                                   self.parent.config_dict['csp']['interval']).round(1)
        self.qcb_cycle_list = [str(i) for i in qcb_cycle_list]
        self.mc_qcb.addItems(self.qcb_cycle_list)
        layout01.addRow(QLabel('Manual cycle'), self.mc_qcb)
        self.c2p_linedit = QLineEdit('')
        layout01.addRow(QLabel('Chi2 power'), self.c2p_linedit)
        self.seg_recorder = SegRecorder(parent=self)
        layout01.addRow(self.seg_recorder)
        # chi2 test results DataFrame
        self.table = pd.DataFrame(index=[], columns=['test period', 'Qp', 'P (-log10)'])
        self.chi2_df_model = TableWidgetA(self.table)
        layout01.addRow(self.chi2_df_model)

        self.csp_table = pd.DataFrame([])
        self.unit_id = 0
        self.mc_index = 0
        self.init_list = [True for _ in range(0, self.parent.nest_row * self.parent.nest_col, 1)]
        self.highlight = None

        self.mc_qcb.currentIndexChanged.connect(self.act_mc_qcb)
        self.p_pb.clicked.connect(self.act_p_pb)
        self.np_pb.clicked.connect(self.act_np_pb)
        self.dp_slider.valueChanged.connect(self.act_pd_slider)
        self.seg_recorder.pb_adopt.clicked.connect(self.seg_recorder.act_pb_apply)
        self.seg_recorder.pb_discard.clicked.connect(self.seg_recorder.act_pb_discard)
        self.seg_recorder.lw_record.itemDoubleClicked.connect(self.seg_recorder.delete_record)
        self.seg_recorder.lw_record.itemClicked.connect(self.seg_recorder.show_record)

        self.setWindowTitle("Adjust cycle ( , )")
        self.setLayout(layout0)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

    def update_dp(self, change: str):
        if change == 'slider':
            slider_value = self.dp_slider.value()
        elif change == 'mc':
            slider_value = self.mc_qcb.currentIndex()
        else:
            slider_value = self.mc_qcb.currentIndex()
        slider_cycle = self.csp_table.loc[slider_value, 'cycle']

        self.double_plot.canvas = self.double_plot
        self.mc_qcb.setCurrentIndex(slider_value)
        self.dp_slider.setValue(slider_value)
        self.double_plot.double_plot(cycle=slider_cycle, loco_series=self.parent.project.rid_series[self.unit_id],
                                     bin_length=self.parent.config_dict['double_plot']['bin_length'])
        self.periodogram.current_qp(self.csp_table.loc[slider_value, "cycle"])
        self.mc_index = slider_value

    def update_pd(self):
        self.periodogram.qp_bar(chi2_df=self.csp_table)

    def refresh(self, unit_id: int):
        self.blocks(True)
        self.unit_id = unit_id
        self.csp_table = self.parent.project.csp_df_list[unit_id]
        nrow, ncol = self.parent.nest_row, self.parent.nest_col

        if self.init_list[unit_id]:
            self.mc_index = self.csp_table.loc[:, 'Qp'].argmax()
            self.init_list[unit_id] = False
        self.update_pd()
        self.dp_slider.setValue(self.mc_index)
        self.mc_qcb.setCurrentIndex(self.mc_index)
        self.update_dp("mc")

        info = [str(i) for i in self.parent.project.detailed_info(unit_id)[0]]
        self.txt_linedit.setPlaceholderText(info[0])
        self.rid_linedit.setPlaceholderText(info[1])
        self.g_linedit.setPlaceholderText(info[2])
        self.eg_linedit.setPlaceholderText(info[3])
        self.chi2_df_model(self.csp_table)
        chi2_power = self.csp_table.loc[self.csp_table.index[self.csp_table.loc[:, "Qp"].argmax()], "chi2 power"]
        self.c2p_linedit.setPlaceholderText(f"{round(chi2_power, 3)} %")

        if "segment" in self.parent.project.info_table.columns:
            record_code = self.parent.project.info_table.loc[self.parent.project.info_table.index[self.unit_id],
                                                             "segment"]
            if type(record_code) is str:
                self.seg_recorder.input_records(record_code)
            elif np.isnan(record_code):
                self.seg_recorder.clean_records()

        unit_id = unit_id + 1
        if unit_id % ncol > 0:
            plot_x, plot_y = unit_id // ncol + 1, unit_id % ncol
        else:
            plot_x, plot_y = unit_id // ncol, ncol
        self.setWindowTitle(f"Adjust cycle ({plot_x} , {plot_y})")
        self.blocks(False)

    def write_unit(self, periodic_pattern: bool, select_index: int):
        df_csp = self.csp_table
        csp_power = (df_csp.loc[df_csp.loc[:, 'chi2 power'] > 0, 'chi2 power'].sum() / df_csp.loc[:, 'Qp'].sum())
        max_result = df_csp.iloc[df_csp.loc[:, 'Qp'].argmax(), :]
        select_result = df_csp.loc[select_index, :]
        param_dict = {
            'periodic_pattern': periodic_pattern,
            'chi2_power': csp_power,
            'chi2_cycle': max_result.loc['cycle'],
            'max_Qp': max_result.loc['Qp'],
            'P_value': max_result.loc['P (-log10)'],
            'select_cycle': select_result.loc['cycle'],
            'select_Qp': select_result.loc['Qp'],
            'select_P': select_result.loc['P (-log10)'],
            "segment": self.seg_recorder.output_records()
        }

        def write_info_df(df: pd.DataFrame, txt_name: str, rid: int, input_dict: dict):
            for col, value in input_dict.items():
                df.loc[(df.loc[:, 'file'] == txt_name) & (
                        df.loc[:, 'region_id'] == int(rid)), col] = (
                    value)
            return df

        self.parent.project.info_table = write_info_df(df=self.parent.project.info_table,
                                                       txt_name=self.parent.project.txt_name,
                                                       rid=self.parent.project.rid[self.unit_id],
                                                       input_dict=param_dict)
        self.parent.project.need_save = True

    def blocks(self, switch: bool):
        if switch:
            self.mc_qcb.blockSignals(True)
            self.dp_slider.blockSignals(True)
        else:
            self.mc_qcb.blockSignals(False)
            self.dp_slider.blockSignals(False)

    def renew_unit(self, periodic_pattern: bool):
        chi2_cycle = self.csp_table.loc[self.csp_table.index[self.csp_table.loc[:, "Qp"].argmax()], "cycle"]
        self.parent.dp_widget.plot_one(self.unit_id, cycle=float(self.qcb_cycle_list[self.mc_index]),
                                       chi2_cycle=chi2_cycle, loco_series=self.parent.project.rid_series[self.unit_id],
                                       bin_length=self.parent.config_dict['double_plot']['bin_length'], normalize=False,
                                       periodic_pattern=periodic_pattern)

    def act_mc_qcb(self):
        self.blocks(True)
        self.update_dp("mc")
        self.blocks(False)

    def act_p_pb(self):
        self.blocks(True)
        self.write_unit(periodic_pattern=True, select_index=self.mc_qcb.currentIndex())
        self.renew_unit(periodic_pattern=True)
        self.blocks(False)
        self.close()

    def act_np_pb(self):
        self.blocks(True)
        self.write_unit(periodic_pattern=False, select_index=self.mc_qcb.currentIndex())
        self.renew_unit(periodic_pattern=False)
        self.blocks(False)
        self.close()

    def act_pd_slider(self):
        self.blocks(True)
        self.highlight = None
        self.update_dp("slider")
        self.blocks(False)

    def close(self):
        super().closeEvent(QCloseEvent())  # Use animated close

    def reject(self):
        self.close()  # Handle dialog cancellation


class SegRecorder(QWidget):
    def __init__(self, parent: AdjustWin):
        super().__init__()
        self.parent = parent

        layout = QGridLayout()
        self.pb_adopt = QPushButton("Adopt")
        self.pb_discard = QPushButton("Discard")
        self.items = [str(i) for i in range(parent.plot_nrows)]
        self.dcb_range = DualCBRange(self.items, self.items, (0, 0))
        self.scroll, self.lw_record = QScrollArea(), QListWidget()
        self.scroll.setWidget(self.lw_record)

        layout.addWidget(self.pb_adopt, 0, 0, 1, 1)
        layout.addWidget(self.pb_discard, 0, 1, 1, 1)
        layout.addWidget(self.dcb_range, 1, 0, 1, 2)
        layout.addWidget(self.scroll, 2, 0, 1, 2)

        self.setLayout(layout)

        self.recorder = []

    def current_record(self, operate: bool):
        cycle_range = self.dcb_range.check()
        if cycle_range == (0, 0):
            return
        cycle_index = self.parent.mc_qcb.currentIndex()
        cycle = self.parent.csp_table.loc[cycle_index, 'cycle']
        # Adopt/Discard(1/0)|cycle|cycle_range(start)-cycle_range(end) (Both sides are included)
        record_code = f"{1 if operate else 0}|{cycle}|{cycle_range[0]}-{cycle_range[1]}"
        return record_code

    @staticmethod
    def restore_params(code: str):
        splits = code.split("|")
        operate, cycle = int(splits[0]), float(splits[1])
        cycle_range = tuple(int(i) for i in splits[2].split("-"))
        return dict(operate=operate, cycle=cycle, cycle_range=cycle_range)

    def convert_text(self, code: str):
        operate, cycle, cycle_range = self.restore_params(code).values()
        return f"|{'A' if operate else 'D'}  |  {cycle} hr  |  {cycle_range[0]} to {cycle_range[1]} rows|"

    def output_records(self):
        if len(self.recorder) == 0:
            return np.nan
        return ";".join(self.recorder)

    def input_records(self, string: str):
        self.clean_records()
        self.recorder = string.split(";")
        for record in self.recorder:
            self.lw_record.addItem(self.convert_text(record))

    def clean_records(self):
        num_records = len(self.recorder)
        for _ in range(num_records):
            self.lw_record.takeItem(0)
        self.recorder = []

    def act_pb_apply(self):
        code = self.current_record(True)
        if code is None:
            return
        self.lw_record.addItem(self.convert_text(code))
        self.recorder.append(code)

    def act_pb_discard(self):
        code = self.current_record(False)
        if code is None:
            return
        self.lw_record.addItem(self.convert_text(code))
        self.recorder.append(code)

    def delete_record(self):
        item_index = self.lw_record.currentRow()
        self.lw_record.takeItem(item_index)
        self.recorder.pop(item_index)

    def show_record(self):
        item_index = self.lw_record.currentRow()
        code = self.recorder[item_index]
        params = self.restore_params(code)
        self.parent.highlight = params["cycle_range"]
        self.parent.double_plot.record_check = True
        # Restore the selected cycle and highlight its row range.
        self.parent.blocks(True)
        self.parent.mc_qcb.setCurrentIndex(np.where(np.array(self.parent.qcb_cycle_list, dtype=float)
                                                    == params["cycle"])[0][0])
        self.parent.blocks(False)
        self.parent.act_mc_qcb()


class Config:
    """Read and write the local, human-readable application configuration."""

    def __init__(self, config_name: str | Path = APP_ROOT / 'config.local.json'):
        config_path = Path(config_name)
        self.config_name = config_path if config_path.is_absolute() else APP_ROOT / config_path
        self.csp_config = {'test_range': (18, 32), 'interval': 0.1, 'threshold': 0.01}
        self.double_plot_config = {'bin_length': 6}
        self.multi_mode = {'default_status': 0, 'show_cycle': 1}
        self.default_config = {
            'time_shifting': 7,
            'info_cols_num': 9,
            'xlsx_name': 'metadata.xlsx',
            'sheet_name': 'metadata',
            'language': 'English',
            'project_path': '',
            'csv_path': '',
            'csp': {'test_range': [18, 32], 'interval': 0.1, 'threshold': 0.01},
            'double_plot': {'bin_length': 6},
            'multi_mode': {'show_cycle': 1, 'default_status': 0}
        }

        self.config = copy.deepcopy(self.default_config)
        if self.config_name.exists():
            with self.config_name.open('r', encoding='utf-8') as config_file:
                loaded_config = json.load(config_file)
            if not isinstance(loaded_config, dict):
                raise ValueError(f'Configuration must be a JSON object: {self.config_name}')
            self.config = self._merge_defaults(self.default_config, loaded_config)
        self.renew()

    @staticmethod
    def _merge_defaults(default: dict, loaded: dict) -> dict:
        merged = copy.deepcopy(default)
        for key, value in loaded.items():
            if isinstance(value, dict) and isinstance(merged.get(key), dict):
                merged[key] = Config._merge_defaults(merged[key], value)
            else:
                merged[key] = value
        return merged

    def to_default(self, part: str | None):
        if part is None:
            self.config = copy.deepcopy(self.default_config)
        elif part == 'csp':
            self.config['csp'] = copy.deepcopy(self.csp_config)
        elif part == 'double_plot':
            self.config['double_plot'] = copy.deepcopy(self.double_plot_config)
        elif part == 'multi_mode':
            self.config['multi_mode'] = copy.deepcopy(self.multi_mode)
        elif part == 'others':
            for key in ['time_shifting', 'xlsx_name', 'sheet_name', 'language']:
                self.config[key] = copy.deepcopy(self.default_config[key])
        else:
            raise ValueError(
                f'Unknown configuration section {part!r}; expected csp, double_plot, multi_mode, others, or None.'
            )

    def renew(self):
        self.config_name.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.config_name.with_suffix(self.config_name.suffix + '.tmp')
        temp_path.write_text(json.dumps(self.config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        temp_path.replace(self.config_name)


def main():
    matplotlib.rc('font', family='Times New Roman')
    app = QApplication(sys.argv)
    icon_path = ASSETS_DIR / 'cvx_icon.png'
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    qss_path = ASSETS_DIR / 'cviewer-light.qss'
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding='utf-8'))
    window = MainWindowENMul()
    window.show()
    return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
