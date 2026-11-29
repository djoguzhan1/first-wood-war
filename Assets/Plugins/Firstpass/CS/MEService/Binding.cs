namespace MEService
{
	public static class Binding
	{
		public delegate void OnInternetStateChangedHandler(InternetState state);

		public delegate void OnServiceInitedHandler(WWW.ResponseState state, User user);

		public delegate void OnRegisterCompletedHandler(WWW.ResponseState state, User user);

		public delegate void OnKeysObtainedHandler(WWW.ResponseState state, string[] keys);

		public delegate void OnSlotCreatedHandler(WWW.ResponseState state, User.Slot slot);

		public delegate void OnStoreItemsGotHandler(WWW.ResponseState state, StoreItem[] items);

		public delegate void OnStoreTransactionCheckedHandler(WWW.ResponseState state);

		public static event OnInternetStateChangedHandler OnInternetStateChanged;

		public static event OnServiceInitedHandler OnServiceInited;

		public static event OnRegisterCompletedHandler OnRegisterCompleted;

		public static event OnKeysObtainedHandler OnKeysObtained;

		public static event OnSlotCreatedHandler OnSlotCreated;

		public static event OnStoreItemsGotHandler OnStoreItemsGot;

		public static event OnStoreTransactionCheckedHandler OnStoreTransactionChecked;

		public static void RaiseOnInternetStateChanged(InternetState state)
		{
			if (Binding.OnInternetStateChanged != null)
			{
				Binding.OnInternetStateChanged(state);
			}
		}

		public static void RaiseOnServiceInited(WWW.ResponseState state, User user)
		{
			if (Binding.OnServiceInited != null)
			{
				Binding.OnServiceInited(state, user);
			}
		}

		public static void RaiseOnRegisterCompleted(WWW.ResponseState state, User user)
		{
			if (Binding.OnRegisterCompleted != null)
			{
				Binding.OnRegisterCompleted(state, user);
			}
		}

		public static void RaiseOnKeysObtained(WWW.ResponseState state, string[] keys)
		{
			if (Binding.OnKeysObtained != null)
			{
				Binding.OnKeysObtained(state, keys);
			}
		}

		public static void RaiseOnSlotCreated(WWW.ResponseState state, User.Slot slot)
		{
			if (Binding.OnSlotCreated != null)
			{
				Binding.OnSlotCreated(state, slot);
			}
		}

		public static void RaiseOnStoreItemsGot(WWW.ResponseState state, StoreItem[] items)
		{
			if (Binding.OnStoreItemsGot != null)
			{
				Binding.OnStoreItemsGot(state, items);
			}
		}

		public static void RaiseOnStoreTransactionChecked(WWW.ResponseState state)
		{
			if (Binding.OnStoreTransactionChecked != null)
			{
				Binding.OnStoreTransactionChecked(state);
			}
		}
	}
}
