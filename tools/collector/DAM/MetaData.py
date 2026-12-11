import datetime as dt
import os
import time as t

import numpy as np
import pandas as pd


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


def ge_summary_gt(folder_path: str, xlsx_name: str = 'metadata.xlsx',
                  sheet_name: str = 'Z50DD25_metadata copy'):
    folder_xlsx = get_file(name_list=[], file_type='xlsx', path=folder_path)
    if xlsx_name not in folder_xlsx:
        raise Exception('No such xlsx file exists in this folder.')
    """
    sheets = opx.load_workbook(filename=f'{folder_path}/{xlsx_name}').sheetnames
    if sheet_name not in sheets:
        raise Exception(f'No such sheet exists in {xlsx_name}.')
    """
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
    # insert empty rows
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
    t0 = t.time()
    date_list = list(
        pd.date_range(start=str(start_datetime).split(sep=' ')[0], periods=days + 1, freq='D'))  # txt2df日期切片
    # 日期格式转换
    target_t = []
    target_t0 = []
    for i in date_list:
        # pd.date_range产生了日期后的'00:00:00'时刻
        # '00:00:00'的时间转换有误，可能是超出了函数的工作范围，需要阅读相关文档——2023.3.12晚留
        date = t.strptime(str(i), '%Y-%m-%d %H:%M:%S')  # '%Y-%m-%d %H:%M:%S'
        date = t.strftime('%d %b %y', date)  # '%d-%b-%y'
        target_t0.append(date)
        if date[0] == '0':
            date = date[1:]
        target_t.append(date)
    # region_id = df_nna.loc[row_index, 'region_id']  # 列数据提取
    # 根据file读取txt并转化为DataFrame
    df_txt = df
    if df_txt.empty:
        return df_txt, df_txt
    # 为减少数据量，预先进行数据日期切片
    # 判断date_list中的最后1个日期是否存在，否则抛弃最后1个日期；多1个日期是为了对齐时间
    if target_t[-1] not in df_txt.iloc[:, 1].tolist():
        target_t = target_t[0:-1]
    df_txt.iloc[:, 1] = pd.to_datetime(df_txt.iloc[:, 1],
                                       format='%d %b %y')  # .apply(lambda x: dt.datetime.strptime(x, '%d %b %y'))
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1].apply(lambda x: x.strftime(format='%d %b %y'))
    # 此时的数据尚未进行时间对齐（为什么会有一组数据从10:00:00开始？偏偏数据量还不少）
    # 判断/计算：根据base_time基准时间对齐全部时间，默认基准时间为"09:00:00"，timedelta类计算时间差异（用于对齐）。若txt开始时间与基准时间相同则跳过
    # 转化：短暂使用[日期]列存储datetime信息，需要将[时刻]列的信息附加到其后并使用strptime方法转换为datetime类
    # 运算：利用先前求得的timedelta进行运算，对齐时间
    # 填写（还原）：将更新后的[日期][时刻]重新填写回相应的列，每行先填写[时刻]，随后覆盖[日期]列
    # 排除：排除所有对齐时间后日期超出范围的行
    df_txt_d = df_txt.loc[df_txt.loc[:, 1].isin(target_t0), :]

    # 根据start_datetime中的time将所有数据全部都处理成'00:00:**'开始的数据
    base_time_txt = dt.datetime.strptime(str(start_datetime), '%Y-%m-%d %H:%M:%S')
    start_time = dt.datetime.strptime(str(start_datetime).split(sep=' ')[0] + ' 00:00:00', '%Y-%m-%d %H:%M:%S')
    diff = base_time_txt - start_time  # time.struct_time需要转化为datetime.datetime对象，才能运算——2023.3.15晚留
    # 时刻-日期对齐，时刻先调整
    # 转化
    # df_txt_d.iloc[:, 1]利用lambda函数在末尾加入' '，加上[2]列
    df_txt_d.iloc[:, 1] = df_txt_d.iloc[:, 1] + ' ' + df_txt_d.iloc[:, 2]
    # pd.to_dataframe转换pd.datetime
    df_txt_d.iloc[:, 1] = pd.to_datetime(df_txt_d.iloc[:, 1],
                                         format='%d %b %y %H:%M:%S')  # .apply(lambda x: dt.datetime.strptime(x, '%d %b %y %H:%M:%S'))
    # 时间对齐
    df_txt_d.iloc[:, 1] = df_txt_d.iloc[:, 1] - diff

    # 填写（还原）
    '''
    for row_txt_d in range(df_txt_d.shape[0]):
        a = df_txt_d.iloc[row_txt_d, 1]
        if pd.notna(df_txt_d.iloc[row_txt_d, 1]):
            # 时刻
            df_txt_d.iloc[row_txt_d, 2] = df_txt_d.iloc[row_txt_d, 1].strftime(format='%H:%M:%S')
            # 日期
    '''
    print(f"Data process costs: {t.time() - t0} sec")

    def rewrite_time(series: pd.Series):
        series.iloc[2] = series.iloc[1].strftime(format='%H:%M:%S')

    df_txt_d.apply(rewrite_time, axis=1)
    df_txt_d.iloc[:, 1] = df_txt_d.iloc[:, 1].apply(lambda x: x.strftime(format='%d %b %y'))

    # 排除：日期外数据（对齐时间产生）
    df_txt_d = df_txt_d.loc[df_txt_d.loc[:, 1].isin(target_t0[:-1]), :]
    return df_txt_d


def bin_series(series_array: np.array, bin_length: int):
    if not series_array.shape[0] % bin_length == 0:
        padding_length = bin_length - (series_array.shape[0] % bin_length)
        series_array = np.concatenate([series_array, np.zeros(shape=[padding_length])], axis=0)
    series_reshape = np.reshape(a=series_array, newshape=(series_array.shape[0] // bin_length, bin_length))
    new_series = np.sum(series_reshape, axis=1)
    return new_series


def format_time_str(string: str, data_split: str = "-"):
    """
    Format nonstandard input time string and return the standard one.
    Standard format: %Y-%m-%d %H:%M:%S (if data_split is "-")
    :param string: input string to be formatted
    :param data_split: symbol used for clock (H:M:S) splitting
    :return: formatted string
    """
    replace_elem = ["/"]
    for elem in replace_elem:
        if elem in string:
            string = string.replace(elem, data_split)
    if len(string.split(":")) == 2:
        string = string + ":00"
    return string


# --- 分界线（2025.4.9） --- #
# 将cycledata.csv中的行按照file列中txt的文件名，拆分成不同的子表。后续的序列也逐个txt依次提取
def txt_extract(df_row: pd.DataFrame, time_shifting_d: int, keep_left: bool,
                txt_dir: str or None = None, dd_start: bool = True, min_days: int = 5):
    file_name = df_row.loc['file'] if txt_dir is None else f"{txt_dir}/{df_row.loc['file']}"

    start = format_time_str(df_row.loc['start_datetime'])
    end = format_time_str(df_row.loc['stop_datetime'])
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

    df_txt = txt2df_2(file_name)
    if df_txt is None:
        return
    df_txt = df_txt.loc[df_txt.iloc[:, 0] != "", :]
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1] + np.array([' ' for _ in range(df_txt.shape[0])]) + df_txt.iloc[:, 2]
    df_txt.iloc[:, 1] = df_txt.iloc[:, 1].apply(lambda x: dt.datetime.strptime(x, '%d %b %y %H:%M:%S'))
    df_txt = df_txt.loc[(start_time <= df_txt.iloc[:, 1]) & (df_txt.iloc[:, 1] <= end_time), :]
    if df_txt.empty:
        if keep_left:
            return df_txt, df_txt.iloc[:, 2].to_list()
        else:
            return df_txt.iloc[:, 10:], df_txt.iloc[:, 2].to_list()
    # insert empty rows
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


def txt_assign(df: pd.DataFrame):
    txt_names = np.unique(df.loc[:, "file"])
    task_dict = {}
    for txt in txt_names:
        task_dict[txt] = df.loc[df.loc[:, "file"] == txt, :]
    return task_dict


def segment_decode(segment):
    if type(segment) is str:
        if len(segment) > 0:
            splits = segment.split(";")
            record = []
            for p, c, r in [i.split("|") for i in splits]:  # p-periodicity; c-cycle; r-range
                record.append(dict(p=True if int(p) == 1 else False, c=float(c),
                                   r=[int(i) for i in r.split("-")]))
            return record
    return np.nan


def exclude_segment(series_len: int, select_cycle: float or None, segment: list):
    exclude = []
    for index, value in enumerate(segment):
        p, c, r = value.values()
        segment[index]["r"] = [int(r[0] * c * 60), int((r[1] + 1) * c * 60)]
    segment = sorted(segment, key=lambda x: x["r"][0])

    seg_r = [[0, 0]] + [i["r"] for i in segment] + [[series_len, series_len]]
    periodicity = True if select_cycle is not None else False
    for index in range(1, len(seg_r) - 1):
        end0, start1 = seg_r[index - 1][1], seg_r[index][0]
        if end0 < start1:
            seg = dict(p=periodicity, c=select_cycle, r=[end0, start1])
            exclude.append(seg)
        if index == len(seg_r) - 2:
            end1, start2 = seg_r[index][1], seg_r[index+1][0]
            if end1 < start2:
                seg = dict(p=periodicity, c=select_cycle, r=[end1, start2])
                exclude.append(seg)
    return exclude


# 输入文件夹地址，读取cycledata.csv，一步提取序列并匹配标签，输出list。但是不把结果直接保存为文件
def extract_data_cycle(dir_path: str, table_name: str, exclude_dead: bool = True, len_min: int or None = 2880):
    """
    One-step extraction of labeled series, which returns 2 lists with periodic / non-periodic series, info,
    and cycle (unit: hour).
    :param dir_path: directory of label table and txt files
    :param table_name: name of label table file (like cycledata.csv)
    :param exclude_dead: if True, skip data marked as dead
    :param len_min: when this param is not None, if segment-specific length < len_min, extract len_min_long series
    started with the first value of the selected range. But if the original series is not long enough,
    then extract as long series as possible
    :return: periodic data, non-periodic data
    """
    data_p, data_np = [], []
    df_cd = pd.read_csv(f"{dir_path}/{table_name}", index_col=[0])
    for txt, df in txt_assign(df_cd).items():
        if exclude_dead:
            df = df.loc[(df.loc[:, "dead"] != "Yes") & np.logical_not(df.loc[:, "chi2_power"].isna()), :]
        else:
            df = df.loc[np.logical_not(df.loc[:, "chi2_power"].isna()), :]

        # filter unlabeled data (rows)
        df = df.loc[np.logical_not(df.loc[:, "select_cycle"].isna()), :]
        if df.empty:
            return [], []

        df_txt = txt_extract(df_row=df.iloc[0, :], time_shifting_d=7, keep_left=False, txt_dir=dir_path)
        # periodic: (series, (genotype, experiment, path, rid), cycle)
        # non-periodic: (series, (genotype, experiment, path, rid))
        for index in df.index:
            df_row = df.loc[index, :]
            rid, periodicity, cycle, segment = tuple(df_row.loc[["region_id", "periodic_pattern",
                                                                 "select_cycle", "segment"]])
            rid = rid - 1
            genotype, experiment = tuple(df_row.loc[["genotype", "experiment_group"]])

            path = f"{dir_path}/{txt}"
            series = df_txt.iloc[:, int(rid)].to_numpy().astype(float)
            info = (genotype, experiment, path, rid)
            segment = segment_decode(segment)
            if type(segment) is not list:
                e2 = [series, info]
                if periodicity:
                    data_p.append(e2 + [cycle])
                else:
                    data_np.append(e2)
            else:
                # exclude record (exclude_seg)
                select_cycle = None  # cycle if periodicity else None
                exclude_seg = exclude_segment(series_len=series.shape[0], select_cycle=select_cycle,
                                              segment=segment)
                for seg_list in (segment, exclude_seg):  # record / exclude record
                    for seg in seg_list[:]:
                        p, c, r = seg.values()
                        """
                        if c == 18:  # 已标记数据里一些残缺的数据周期会被记为“18”，目前做手动排除
                            continue
                        """
                        if len_min is not None:
                            if series.shape[0] - r[0] < len_min:
                                series_seg = series[r[0]:]
                            else:
                                series_seg = series[r[0]: r[0] + len_min]
                        else:
                            series_seg = series[r[0]: r[1]]
                        e2 = [series_seg, info]
                        # 这里应根据循环下从item解包的 p, c, r 中的 p 布尔值，确定数据应该归入 data_p 还是 data_np
                        # periodicity 是整条序列的周期性标记，在存在 segment 标记时以 segment 为主
                        # 直接替换 periodicity 为 p 即可 ——2025.6.20
                        if p:
                            data_p.append(e2 + [c])
                        else:
                            data_np.append(e2)
    return data_p, data_np


def segment_extract_pattern_data(series, segment_str: str, padding: bool = True):
    sp_list, nsp_list = [], []  # same-pattern list, non-same-pattern list

    segment = segment_decode(segment_str)
    for record in segment:
        p, c, r = record.values()
        """
        if not p or c == 18:
            continue
        """
        cycle_len = int(c * 60)
        max_row_num = series.shape[0] // cycle_len

        # divide series into rows while row length's equal to c (cycle)
        series_row_list = [series[(i - 1) * cycle_len:i * cycle_len]
                           for i in range(1, max_row_num + 1, 1)]
        index_list = [i for i in range(r[0] - 1, r[1] + 1) if i < max_row_num - 1]
        if len(index_list) > 1:
            for index in index_list:
                if_sp = True
                edge = [index_list[0], index_list[1]]

                if index < edge[0]:
                    if index > 0:
                        start, end = index - 1, index
                        if_sp = False
                    else:
                        continue
                elif index == edge[1]:
                    if index < max_row_num - 1:
                        start, end = index, index + 1
                        if_sp = False
                    else:
                        continue
                else:
                    start, end = index, index + 1
                # append series according to start-end and if_sp
                series_pair = np.concatenate([series_row_list[start], series_row_list[end]], axis=0)
                if if_sp:
                    sp_list.append((series_pair, (p, c, (start, end))))
                else:
                    nsp_list.append((series_pair, (p, c, (start, end))))
        elif len(index_list) == 1:
            if_sp = False
            index = index_list[0]

            if index > 0:
                start, end = index - 1, index
                # append series according to start-end and if_sp
                series_pair = np.concatenate([series_row_list[start], series_row_list[end]], axis=0)
                if if_sp:
                    sp_list.append((series_pair, (p, c, (start, end))))
                else:
                    nsp_list.append((series_pair, (p, c, (start, end))))

            if index < max_row_num - 1:
                start, end = index, index + 1
                # append series according to start-end and if_sp
                series_pair = np.concatenate([series_row_list[start], series_row_list[end]], axis=0)
                if if_sp:
                    sp_list.append((series_pair, (p, c, (start, end))))
                else:
                    nsp_list.append((series_pair, (p, c, (start, end))))

    return sp_list, nsp_list


def direct_extract_pattern_data(series):
    sp_list, nsp_list = [], []  # same-pattern list, non-same-pattern list

    return sp_list, nsp_list


# 输入文件夹地址，读取cycledata.csv，一步提取序列并匹配标签，输出list。但是不把结果直接保存为文件
def extract_data_pattern(dir_path: str, table_name: str, exclude_dead: bool = True):
    """
    One-step extraction of labeled series, which returns 2 lists with periodic / non-periodic series, info,
    and cycle (unit: hour).
    :param dir_path: directory of label table and txt files
    :param table_name: name of label table file (like cycledata.csv)
    :param exclude_dead: if True, skip data marked as dead
    :return: same-pattern data, non-same-pattern data
    """
    data_sp, data_nsp = [], []
    df_cd = pd.read_csv(f"{dir_path}/{table_name}", index_col=[0])
    for txt, df in txt_assign(df_cd).items():
        if exclude_dead:
            df = df.loc[(df.loc[:, "dead"] != "Yes") & np.logical_not(df.loc[:, "chi2_power"].isna()), :]
        else:
            df = df.loc[np.logical_not(df.loc[:, "chi2_power"].isna()), :]

        # filter unlabeled data (rows)
        df = df.loc[np.logical_not(df.loc[:, "select_cycle"].isna()), :]
        if df.empty:
            return [], []

        df_txt = txt_extract(df_row=df.iloc[0, :], time_shifting_d=7, keep_left=False, txt_dir=dir_path)
        # periodic: (series, (genotype, experiment, path, rid), cycle)
        # non-periodic: (series, (genotype, experiment, path, rid))
        for index in df.index:
            df_row = df.loc[index, :]
            rid, periodicity, cycle, segment = tuple(df_row.loc[["region_id", "periodic_pattern",
                                                                 "select_cycle", "segment"]])
            rid = rid - 1
            genotype, experiment = tuple(df_row.loc[["genotype", "experiment_group"]])

            path = f"{dir_path}/{txt}"
            series = df_txt.iloc[:, int(rid)].to_numpy().astype(float)
            info = (genotype, experiment, path, rid)
            if len(segment) > 0 if type(segment) is str else False:
                series_sp, series_nsp = segment_extract_pattern_data(series, segment)
            else:
                series_sp, series_nsp = direct_extract_pattern_data(series)
            series_sp, series_nsp = [[x, y, info] for x, y in series_sp], [[x, y, info] for x, y in series_nsp]
            data_sp, data_nsp = data_sp + series_sp, data_nsp + series_nsp

    return data_sp, data_nsp
