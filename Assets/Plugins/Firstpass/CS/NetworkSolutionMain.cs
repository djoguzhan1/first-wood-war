using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Threading;
using MEService;
using UnityEngine;

public class NetworkSolutionMain : MonoBehaviourExt
{
	public struct RPCDowncastArray
	{
		public MonoBehaviour monob;

		public MethodInfo mInfo;

		public object[] parameters;

		private static bool createdEmpty;

		private static RPCDowncastArray emptyStruct;

		public static RPCDowncastArray Empty
		{
			get
			{
				if (!createdEmpty)
				{
					emptyStruct = default(RPCDowncastArray);
					createdEmpty = true;
				}
				return emptyStruct;
			}
		}

		public RPCDowncastArray(MonoBehaviour monob, MethodInfo mInfo, object[] parameters)
		{
			this.monob = monob;
			this.mInfo = mInfo;
			this.parameters = parameters;
		}
	}

	public WindowExt waitingWin;

	public static NetworkView netView = null;

	public static NetworkSolutionView netSView = null;

	public static NetworkSolutionMain instance;

	public static float ping = 0f;

	private Dictionary<int, NetworkSolutionView> networkSolutionViewList = new Dictionary<int, NetworkSolutionView>();

	private Dictionary<int, NetworkPackageStruct> networkSolutionViewListBuffer = new Dictionary<int, NetworkPackageStruct>();

	private static int currentAllocatedId = 0;

	public static NetworkSolutionPlayer currentPlayer = new NetworkSolutionPlayer(-1);

	public void Awake()
	{
		instance = this;
		netView = base.networkView;
		netSView = GetComponent<NetworkSolutionView>();
		currentAllocatedId = 0;
		currentPlayer = new NetworkSolutionPlayer(0);
		Reset();
	}

	public static void AddMsgCounter(string method)
	{
	}

	public static string GetMsgs()
	{
		return string.Empty;
	}

	public static bool offlineAndMe(NSTargets target)
	{
		if ((!NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode) && (target == NSTargets.All || target == NSTargets.AllBuffered))
		{
			return true;
		}
		return false;
	}

	public static bool isMe(int playerId)
	{
		if (!NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode)
		{
			return true;
		}
		if (playerId == currentPlayer.id)
		{
			return true;
		}
		return false;
	}

	public static bool CheckTypeMatch(ParameterInfo[] parameters, Type[] types)
	{
		if (parameters.Length < types.Length)
		{
			return false;
		}
		int num = 0;
		foreach (Type type in types)
		{
			if (type != null && parameters[num].ParameterType != type)
			{
				return false;
			}
			num++;
		}
		return true;
	}

	public static void GameCenterBytesReceived(byte[] bytes)
	{
		netSView.OnNSViewRPCReceived(bytes);
	}

	[RPC]
	public void RPCDowncastCallNetView(int viewId, int playerId, string method, params object[] parameters)
	{
		Debug.Log(viewId + string.Empty + playerId + string.Empty + method);
	}

	public static void RPCDowncastCall(NetworkSolutionView nsView, string method, params object[] parameters)
	{
		MonoBehaviour[] monobs = nsView.GetComponents<MonoBehaviour>();
		Threading.AddTask(delegate
		{
			Type[] array = Type.EmptyTypes;
			if (parameters.Length > 0)
			{
				array = new Type[parameters.Length];
				int num = 0;
				object[] array2 = parameters;
				foreach (object obj in array2)
				{
					if (obj == null)
					{
						array[num] = null;
					}
					else
					{
						array[num] = obj.GetType();
					}
					num++;
				}
			}
			MonoBehaviour[] array3 = monobs;
			foreach (MonoBehaviour monoBehaviour in array3)
			{
				Type type = monoBehaviour.GetType();
				List<MethodInfo> list = null;
				if (nsView.monoRPCMethodsCache.ContainsKey(type))
				{
					list = nsView.monoRPCMethodsCache[type];
				}
				list = null;
				if (list == null)
				{
					List<MethodInfo> list2 = new List<MethodInfo>();
					MethodInfo[] methods = type.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
					for (int k = 0; k < methods.Length; k++)
					{
						if (methods[k].IsDefined(typeof(RPC), inherit: false))
						{
							list2.Add(methods[k]);
						}
					}
					List<MethodInfo> list3 = list2;
					nsView.monoRPCMethodsCache[type] = list3;
					list = list3;
				}
				if (list != null)
				{
					foreach (MethodInfo item in list)
					{
						if (item.Name == method)
						{
							ParameterInfo[] parameters2 = item.GetParameters();
							if (parameters2.Length == array.Length && CheckTypeMatch(parameters2, array))
							{
								return new RPCDowncastArray(monoBehaviour, item, parameters);
							}
						}
					}
				}
			}
			return RPCDowncastArray.Empty;
		}, RPCDowncastCallCompleted);
	}

	private static void RPCDowncastCallCompleted(RPCDowncastArray found)
	{
		if (!found.Equals(RPCDowncastArray.Empty) && !(found.monob == null) && found.parameters != null && found.mInfo != null)
		{
			object obj = found.mInfo.Invoke(found.monob, found.parameters);
			if (found.mInfo.ReturnType == typeof(IEnumerator))
			{
				found.monob.StartCoroutine((IEnumerator)obj);
			}
		}
	}

	public static void Reset()
	{
		instance.networkSolutionViewList = new Dictionary<int, NetworkSolutionView>();
		RegisterNetworkSolutionView(netSView);
	}

	public static void ResetBuffer()
	{
		instance.networkSolutionViewListBuffer.Clear();
	}

	public static void RegisterNetworkSolutionView(NetworkSolutionView netView)
	{
		if (!(netView == null) && netView.viewId != null && !(instance == null))
		{
			if (!instance.networkSolutionViewList.ContainsKey(netView.viewId.id))
			{
				instance.networkSolutionViewList.Add(netView.viewId.id, netView);
				ScanBuffer(netView.viewId.id);
			}
			else if (netView.viewId.id != -9999 || netView.viewId.player.id != -1)
			{
				instance.networkSolutionViewList[netView.viewId.id] = netView;
			}
		}
	}

	public static void UnRegisterNetworkSolutionView(NetworkSolutionView netView)
	{
		if (!(netView == null) && netView.viewId != null && !(instance == null) && instance.networkSolutionViewList.ContainsKey(netView.viewId.id))
		{
			instance.networkSolutionViewList.Remove(netView.viewId.id);
		}
	}

	public static void RegisterBufferItem(NetworkPackageStruct unpacked)
	{
		if (!instance.networkSolutionViewListBuffer.ContainsKey(unpacked.id.id))
		{
			instance.networkSolutionViewListBuffer.Add(unpacked.id.id, unpacked);
		}
	}

	private static void ScanBuffer(int id)
	{
		if (instance.networkSolutionViewListBuffer.ContainsKey(id))
		{
			NetworkPackageStruct value = null;
			instance.networkSolutionViewListBuffer.TryGetValue(id, out value);
			if (netSView != null && value != null)
			{
				NetworkSolutionView nsView = Find(value.id);
				netSView.callUnpackedResult(nsView, value);
			}
			instance.networkSolutionViewListBuffer.Remove(id);
		}
	}

	public static NetworkSolutionView Find(NetworkSolutionViewID viewID)
	{
		if (viewID == null)
		{
			return null;
		}
		if (viewID.player == null)
		{
			return null;
		}
		NetworkSolutionView value = null;
		instance.networkSolutionViewList.TryGetValue(viewID.id, out value);
		return value;
	}

	public static int AllocateNetworkID()
	{
		if (!Application.isPlaying)
		{
			currentPlayer.id = -1;
		}
		currentAllocatedId++;
		return currentPlayer.getAllocatedId(currentAllocatedId);
	}

	public static bool IsMainThread()
	{
		if (Thread.CurrentThread.GetApartmentState() == ApartmentState.STA && !Thread.CurrentThread.IsBackground && !Thread.CurrentThread.IsThreadPoolThread && Thread.CurrentThread.IsAlive)
		{
			return true;
		}
		return false;
	}
}
