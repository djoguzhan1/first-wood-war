using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using MEService;
using UnityEngine;

[AddComponentMenu("Network Solution/Network Solution View")]
[ExecuteInEditMode]
public class NetworkSolutionView : IgnoreTime
{
	public static bool onlineMode;

	public static bool lobbyMode;

	public static bool skirmishMode;

	[SerializeField]
	public NetworkSolutionViewID viewId;

	public bool setup;

	public Dictionary<Type, List<MethodInfo>> monoRPCMethodsCache = new Dictionary<Type, List<MethodInfo>>();

	public void Awake()
	{
		OnEnable();
	}

	public void OnEnable()
	{
		if (!Application.isPlaying)
		{
			setupSceneID();
		}
		if (setup && Application.isPlaying)
		{
			NetworkSolutionMain.RegisterNetworkSolutionView(this);
		}
	}

	public void OnDisable()
	{
		if (Application.isPlaying)
		{
			NetworkSolutionMain.UnRegisterNetworkSolutionView(this);
		}
	}

	public bool isMine()
	{
		if (!onlineMode)
		{
			return true;
		}
		if (viewId.player.id == NetworkSolutionMain.currentPlayer.id)
		{
			return true;
		}
		return false;
	}

	public NetworkSolutionViewID setupSceneID()
	{
		if (setup && viewId != null)
		{
			setup = true;
			return viewId;
		}
		setup = true;
		viewId = new NetworkSolutionViewID(mainThread: true);
		return viewId;
	}

	public void setViewID(NetworkSolutionViewID viewID)
	{
		viewId = viewID;
		viewId.player = viewID.player;
		NetworkSolutionMain.RegisterNetworkSolutionView(this);
	}

	public NetworkSolutionViewID getViewID()
	{
		return viewId;
	}

	public void RPC(MonoBehaviour monob, MethodInfo mInfo, NSTargets target, params object[] parameters)
	{
		if (!lobbyMode && NetworkSolutionMain.offlineAndMe(target))
		{
			object obj = mInfo.Invoke(monob, parameters);
			if (mInfo.ReturnType == typeof(IEnumerator))
			{
				StartCoroutine((IEnumerator)obj);
			}
		}
		else if (!skirmishMode && onlineMode)
		{
			RPC(mInfo.Name, target, parameters);
		}
	}

	public void RPC(string method, NSTargets target, params object[] parameters)
	{
		NetworkSolutionMain.AddMsgCounter(method);
		if (!lobbyMode && NetworkSolutionMain.offlineAndMe(target))
		{
			NetworkSolutionMain.RPCDowncastCall(this, method, parameters);
			return;
		}
		NetworkSolutionViewID id = getViewID();
		NetworkSolutionPlayer player = NetworkSolutionMain.currentPlayer;
		Threading.AddTask(delegate
		{
			NetworkPackage networkPackage = new NetworkPackage(id, target, player, method, parameters);
			networkPackage.packedData = networkPackage.ToByteArray();
			return networkPackage;
		}, compressedData);
	}

	private void compressedData(NetworkPackage packData)
	{
		sendRPC(packData.getData().method, packData.getData().target, packData.packedData);
		packData = null;
	}

	private void sendRPC(string method, NSTargets target, byte[] data)
	{
	}

	[RPC]
	public void OnNSViewRPCReceived(byte[] data)
	{
		StartCoroutine(NSViewResult(data, withTimeout: false));
	}

	public IEnumerator NSViewResult(byte[] data, bool withTimeout)
	{
		if (withTimeout && NetworkSolutionMain.ping > 0f)
		{
			if (Time.timeScale == 0f)
			{
				yield return StartCoroutine(WaitForSecondsIgnore(NetworkSolutionMain.ping));
			}
			else
			{
				yield return new WaitForSeconds(NetworkSolutionMain.ping);
			}
		}
		byte[] data2 = default(byte[]);
		Threading.AddTask(delegate
		{
			NetworkPackage networkPackage = new NetworkPackage(data2);
			return networkPackage.getData();
		}, uncompressedData);
	}

	private void uncompressedData(NetworkPackageStruct unpacked)
	{
		if (unpacked != null)
		{
			NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(unpacked.id);
			if (networkSolutionView == null && (unpacked.target == NSTargets.OthersBuffered || unpacked.target == NSTargets.AllBuffered))
			{
				NetworkSolutionMain.RegisterBufferItem(unpacked);
			}
			else
			{
				callUnpackedResult(networkSolutionView, unpacked);
			}
		}
	}

	public void callUnpackedResult(NetworkSolutionView nsView, NetworkPackageStruct unpacked)
	{
		if (!(nsView == null))
		{
			NetworkSolutionMain.RPCDowncastCall(nsView, unpacked.method, unpacked.data);
		}
	}
}
