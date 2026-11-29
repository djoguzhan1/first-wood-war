using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
namespace MEService
{
	public class Instance : MonoBehaviourExt
	{
		private InternetState _internetState;

		private Action<WWW.ResponseState, User> _initCallback;

		private Action<WWW.ResponseState, User> registerUserCallback;

		public int registerUserIteration;

		private Action<WWW.ResponseState, string[]> getKeysCallback;

		private Action<WWW.ResponseState, User.Slot> createSlotCallback;

		private Action<WWW.ResponseState, StoreItem[]> getStoreItemsCallback;

		private Action<WWW.ResponseState> checkStoreTransactionCallback;

		private UnityEngine.WWW www;

		private float pingInternetTimer = Config.InternetCheckTimeout;

		private uint pingDisconnectCounter;

		public InternetState internetState
		{
			get
			{
				return _internetState;
			}
			private set
			{
				InternetState internetState = _internetState;
				if (value != InternetState.NotChecked)
				{
					_internetState = value;
				}
				if (internetState != value)
				{
					Binding.RaiseOnInternetStateChanged(value);
				}
			}
		}

		public void SetInternetState(InternetState state)
		{
			internetState = state;
		}

		public void Reset()
		{
			Service.inited = false;
			internetState = InternetState.NotChecked;
		}

		private void OnEnable()
		{
			internetState = InternetState.NotChecked;
			Binding.OnInternetStateChanged += OnInternetStateChanged;
		}

		private void OnDisable()
		{
			Binding.OnInternetStateChanged -= OnInternetStateChanged;
		}

		private void Update()
		{
			pingInternet();
		}

		public void sendInit(Dictionary<string, Service.InitItem> list, Action<WWW.ResponseState, User> callback)
		{
			_initCallback = callback;
			_onSendInit(WWW.ResponseState.Success, null);
		}

		private void _onSendInit(WWW.ResponseState state, IDictionary json)
		{
			if (state == WWW.ResponseState.Success || state == WWW.ResponseState.OfflineMode)
			{
				Service.user.Setup(json);
				Service.user.UpdateOID();
			}
			if (_initCallback != null)
			{
				_initCallback(state, Service.user);
			}
		}

		public void registerUser(Action<WWW.ResponseState, User> callback, bool init, WWW.Method method = WWW.Method.Register)
		{
			StartCoroutine(_registerUser(callback, init, method));
		}

		private IEnumerator _registerUser(Action<WWW.ResponseState, User> callback, bool init, WWW.Method method = WWW.Method.Register)
		{
			int iIteration = 0;
			yield return false;
			registerUserCallback = callback;
			if (method == WWW.Method.SaveUserName || method == WWW.Method.GetScores || method == WWW.Method.CheckStoreTransaction || method == WWW.Method.GetStoreItems || method == WWW.Method.GetKeys)
			{
				Dictionary<string, string> data = new Dictionary<string, string>();
				WWW www = new WWW(method, data, _onRegisterUser);
				StartCoroutine(www.Wait());
			}
			else
			{
				_onRegisterUser(WWW.ResponseState.Success, null);
				yield return false;
			}
		}

		private void _onRegisterUser(WWW.ResponseState state, IDictionary json)
		{
			if (state == WWW.ResponseState.Success || state == WWW.ResponseState.OfflineMode)
			{
				Service.user.Setup(json);
				Service.user.UpdateOID();
				if (json != null && json.Contains("userName"))
				{
					Service.user.username = (string)json["userName"];
				}
			}
			registerUserCallback(state, Service.user);
		}

		public void getKeys(Action<WWW.ResponseState, string[]> callback)
		{
			getKeysCallback = callback;
			WWW wWW = new WWW(WWW.Method.GetKeys, _onGetKeys);
			StartCoroutine(wWW.Wait());
		}

		public void createSlot(Action<WWW.ResponseState, User.Slot> callback, string name)
		{
			createSlotCallback = callback;
			Dictionary<string, string> dictionary = new Dictionary<string, string>();
			dictionary.Add("slotname", name);
			_onCreateSlot(WWW.ResponseState.Success, null);
		}

		public void getStoreItems(Action<WWW.ResponseState, StoreItem[]> callback)
		{
			getStoreItemsCallback = callback;
			WWW wWW = new WWW(WWW.Method.GetStoreItems, _onStoreItemsGot);
			StartCoroutine(wWW.Wait());
		}

		public void checkStoreTransaction(string transactionIdentifier, string productIdentifier, int quantity, string base64EncodedTransactionReceipt, string signature, Action<WWW.ResponseState> callback)
		{
			checkStoreTransactionCallback = callback;
			Dictionary<string, string> dictionary = new Dictionary<string, string>();
			dictionary.Add("transactionIdentifier", transactionIdentifier);
			dictionary.Add("productIdentifier", productIdentifier);
			dictionary.Add("quantity", quantity.ToString());
			dictionary.Add("signature", signature);
			dictionary.Add("base64EncodedTransactionReceipt", base64EncodedTransactionReceipt);
			WWW wWW = new WWW(WWW.Method.CheckStoreTransaction, dictionary, _checkStoreTransaction);
			StartCoroutine(wWW.Wait());
		}

		private void _checkStoreTransaction(WWW.ResponseState state, IDictionary json)
		{
			checkStoreTransactionCallback(state);
		}

		private void _onStoreItemsGot(WWW.ResponseState state, IDictionary json)
		{
			List<StoreItem> list = new List<StoreItem>();
			if (state == WWW.ResponseState.Success && json["items"] is IList list2)
			{
				foreach (IDictionary item in list2)
				{
					list.Add(new StoreItem(item));
				}
			}
			StoreItems.items = list.ToArray();
			getStoreItemsCallback(state, StoreItems.items);
		}

		private void _onCreateSlot(WWW.ResponseState state, IDictionary json)
		{
			User.Slot slot = User.Slot.Empty;
			uint num = 0u;
			string empty = string.Empty;
			if (state == WWW.ResponseState.Success)
			{
				if (json != null)
				{
					num = uint.Parse(json["slotid"].ToString());
					empty = json["slotname"].ToString();
					slot = new User.Slot(num, empty);
					Service.user.slots.createNew(slot);
				}
				else
				{
					Service.user.slots.createNew();
				}
			}
			createSlotCallback(state, slot);
		}

		private void _onGetKeys(WWW.ResponseState state, IDictionary json)
		{
			string[] array = new string[0];
			if (state == WWW.ResponseState.Success && json["keys"] is IList list)
			{
				array = new string[list.Count];
				int num = 0;
				foreach (object item in list)
				{
					array[num] = (string)item;
					num++;
				}
			}
			getKeysCallback(state, array);
		}

		private void OnInternetStateChanged(InternetState state)
		{
			if (state == InternetState.Connected)
			{
				Service.RestoreLogEvents();
				if (Service.user.id == 0 || !Service.inited)
				{
					Service.inited = false;
				}
				else
				{
					Service.RegisterUser();
				}
			}
			if (!Service.inited)
			{
				Service.RegisterUser(Service.InitCompleted, init: true);
			}
		}

		private void pingInternet()
		{
			pingInternetTimer += 0.01f;
			if (pingInternetTimer > Config.InternetCheckTimeout)
			{
				if (www != null && !www.isDone)
				{
					pingDisconnectCounter++;
					if (pingDisconnectCounter > 3 || internetState == InternetState.NotChecked)
					{
						pingDisconnectCounter = 0u;
						internetState = InternetState.Disconnected;
					}
				}
				pingInternetTimer = 0f;
				www = null;
				www = new UnityEngine.WWW(Config.InternetCheckIP);
			}
			if (www == null || !www.isDone)
			{
				return;
			}
			if (string.IsNullOrEmpty(www.error))
			{
				pingDisconnectCounter = 0u;
				internetState = InternetState.Connected;
			}
			else
			{
				pingDisconnectCounter++;
				if (pingDisconnectCounter > 3 || internetState == InternetState.NotChecked)
				{
					pingDisconnectCounter = 0u;
					internetState = InternetState.Disconnected;
				}
			}
			www = null;
		}
	}
}
