using System;
using System.Collections.Generic;
using UnityEngine;
namespace MEService
{
	public static class Service
	{
		public struct InitItem
		{
			public string key;

			public uint slotId;

			public double value;

			public InitItem(string key, uint slotId, double value)
			{
				this.key = key;
				this.slotId = slotId;
				this.value = value;
			}
		}

		public static bool inited = false;

		public static Instance instance;

		private static bool initing = false;

		public static OfflineLogs offlineLogs = new OfflineLogs();

		public static User user = new User();

		private static Dictionary<string, InitItem> initValues = new Dictionary<string, InitItem>();

		public static void Init()
		{
			if (inited && instance != null)
			{
				instance.Reset();
			}
			else if (!initing)
			{
				initing = true;
				if (instance == null)
				{
					GameObject gameObject = new GameObject("MEService-" + Config.ServiceID);
					UnityEngine.Object.DontDestroyOnLoad(gameObject);
					instance = gameObject.AddComponent<Instance>();
					gameObject.AddComponent<Threading>();
					gameObject.AddComponent<SysInfo>();
					Application.runInBackground = true;
					gameObject = null;
				}
				Log.enabled = true;
				Log.exceptionEnabled = true;
			}
		}

		public static void Reset()
		{
			if (instance != null)
			{
				instance.Reset();
			}
		}

		public static void InitCompleted(WWW.ResponseState state, User user)
		{
			inited = ((state == WWW.ResponseState.Success || state == WWW.ResponseState.OfflineMode) ? true : false);
			initing = false;
			Binding.RaiseOnServiceInited(state, Service.user);
		}

		public static void SetInitValue(string key, uint slotId, double value)
		{
			InitItem value2 = new InitItem(key, slotId, value);
			string slotKey = Misc.GetSlotKey(slotId, key);
			if (!initValues.ContainsKey(slotKey))
			{
				initValues.Add(slotKey, value2);
			}
			else
			{
				initValues[slotKey] = value2;
			}
		}

		public static void SendInit(Action<WWW.ResponseState, User> callback)
		{
			instance.sendInit(initValues, callback);
		}

		public static uint GetOperationId()
		{
			if (user == null)
			{
				return 0u;
			}
			return user.operationId + 1;
		}

		public static void RegisterUser()
		{
			RegisterUser(null);
		}

		public static void RegisterUser(bool init)
		{
			RegisterUser(null, init);
		}

		public static void RegisterUser(Action<WWW.ResponseState, User> callback)
		{
			RegisterUser(callback, init: false);
		}

		public static void RegisterUser(Action<WWW.ResponseState, User> callback, bool init)
		{
			if (!inited && !init)
			{
				Log.Error(1);
				return;
			}
			if (callback == null)
			{
				callback = Binding.RaiseOnRegisterCompleted;
			}
			instance.registerUser(callback, init);
		}

		public static void SaveUserData(Action<WWW.ResponseState, User> callback, WWW.Method method)
		{
			if (!inited)
			{
				Log.Error(1);
				return;
			}
			if (callback == null)
			{
				callback = Binding.RaiseOnRegisterCompleted;
			}
			instance.registerUser(callback, init: false, method);
		}

		public static void SetValueRaw(string key, object value)
		{
		}

		public static void ResetValues()
		{
		}

		public static void SetValue(uint slotId, string key, double value)
		{
			AddLogEvent(slotId, key, value, "set");
		}

		public static void AddValue(uint slotId, string key, double value)
		{
			AddLogEvent(slotId, key, value, "add");
		}

		public static void SubValue(uint slotId, string key, double value)
		{
			AddLogEvent(slotId, key, value, "subtract");
		}

		private static void AddLogEvent(uint slotId, string key, double value, string type)
		{
			PlayerPrefs.SetInt("MEService.event.listlog", PlayerPrefs.GetInt("MEService.event.listlog", 0) + 1);
			int num = PlayerPrefs.GetInt("MEService.event.listlog", 0);
			string value2 = Misc.GenerateHash(num.ToString());
			double num2 = user.properties.calcValue(slotId, key, type, value);
			string text = Misc.GenerateHash(key + slotId + num + type + value + num2);
			PlayerPrefs.SetString("MEService.event.listlog.hash", value2);
			string slotKey = Misc.GetSlotKey(slotId, key, num);
			PlayerPrefs.SetString("MEService.event." + num + ".key", key);
			PlayerPrefs.SetInt("MEService.event." + num + ".slotId", (int)slotId);
			PlayerPrefs.SetFloat("MEService.event." + slotKey, (float)value);
			PlayerPrefs.SetString("MEService.event." + slotKey + ".type", type);
			PlayerPrefs.SetFloat("MEService.event." + slotKey + ".currentValue", (float)num2);
			PlayerPrefs.SetString("MEService.event." + slotKey + ".hash", text);
			offlineLogs.Add(key, slotId, value, type, num2, num, text);
		}

		public static void RestoreLogEvents()
		{
			int num = PlayerPrefs.GetInt("MEService.event.listlog", 0);
			if (num <= 0)
			{
				return;
			}
			uint num2 = 0u;
			string empty = string.Empty;
			double num3 = 0.0;
			double num4 = 0.0;
			string empty2 = string.Empty;
			string empty3 = string.Empty;
			for (int i = 1; i <= num; i++)
			{
				empty = PlayerPrefs.GetString("MEService.event." + i + ".key", string.Empty);
				num2 = (uint)PlayerPrefs.GetInt("MEService.event." + i + ".slotId", 0);
				if (empty != string.Empty)
				{
					string slotKey = Misc.GetSlotKey(num2, empty, i);
					num3 = PlayerPrefs.GetFloat("MEService.event." + slotKey, 0f);
					num4 = PlayerPrefs.GetFloat("MEService.event." + slotKey + ".currentValue", 0f);
					empty2 = PlayerPrefs.GetString("MEService.event." + slotKey + ".type", string.Empty);
					empty3 = PlayerPrefs.GetString("MEService.event." + slotKey + ".hash", string.Empty);
					offlineLogs.Add(empty, num2, num3, empty2, num4, i, empty3);
					PlayerPrefs.DeleteKey("MEService.event." + slotKey);
					PlayerPrefs.DeleteKey("MEService.event." + slotKey + ".currentValue");
					PlayerPrefs.DeleteKey("MEService.event." + slotKey + ".type");
					PlayerPrefs.DeleteKey("MEService.event." + slotKey + ".hash");
				}
				PlayerPrefs.DeleteKey("MEService.event." + i + ".key");
				PlayerPrefs.DeleteKey("MEService.event." + i + ".slotId");
			}
		}

		public static void CheckStoreTransaction(string transactionIdentifier, string productIdentifier, int quantity, string base64EncodedTransactionReceipt)
		{
			CheckStoreTransaction(transactionIdentifier, productIdentifier, quantity, base64EncodedTransactionReceipt, null);
		}

		public static void CheckStoreTransaction(string transactionIdentifier, string productIdentifier, int quantity, string base64EncodedTransactionReceipt, Action<WWW.ResponseState> callback)
		{
			CheckStoreTransaction(transactionIdentifier, productIdentifier, quantity, base64EncodedTransactionReceipt, string.Empty, callback);
		}

		public static void CheckStoreTransaction(string transactionIdentifier, string productIdentifier, int quantity, string base64EncodedTransactionReceipt, string signature, Action<WWW.ResponseState> callback)
		{
			if (!inited)
			{
				Log.Error(1);
				return;
			}
			if (callback == null)
			{
				callback = Binding.RaiseOnStoreTransactionChecked;
			}
			instance.checkStoreTransaction(transactionIdentifier, productIdentifier, quantity, base64EncodedTransactionReceipt, signature, callback);
		}

		public static void GetStoreItems()
		{
			GetStoreItems(null);
		}

		public static void GetStoreItems(Action<WWW.ResponseState, StoreItem[]> callback)
		{
			if (!inited)
			{
				Log.Error(1);
				return;
			}
			if (callback == null)
			{
				callback = Binding.RaiseOnStoreItemsGot;
			}
			instance.getStoreItems(callback);
		}

		public static void CreateSlot(string name)
		{
			CreateSlot(name, null);
		}

		public static void CreateSlot(string name, Action<WWW.ResponseState, User.Slot> callback)
		{
			if (!inited)
			{
				Log.Error(1);
				return;
			}
			if (callback == null)
			{
				callback = Binding.RaiseOnSlotCreated;
			}
			instance.createSlot(callback, name);
		}

		public static void GetKeys()
		{
			GetKeys(null);
		}

		public static void GetKeys(Action<WWW.ResponseState, string[]> callback)
		{
			if (!inited)
			{
				Log.Error(1);
				return;
			}
			if (callback == null)
			{
				callback = Binding.RaiseOnKeysObtained;
			}
			instance.getKeys(callback);
		}
	}
}
