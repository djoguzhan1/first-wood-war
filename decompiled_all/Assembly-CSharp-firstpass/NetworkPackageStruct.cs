using System;
using System.Runtime.Serialization;

[Serializable]
public class NetworkPackageStruct : ISerializable
{
	public NetworkSolutionViewID id;

	public NetworkSolutionPlayer player;

	public int viewId;

	public int viewPlayerId;

	public int playerId;

	public string method = string.Empty;

	public object[] data;

	public uint[] dataTypes;

	public int targetInt;

	public NSTargets target;

	public NetworkPackageStruct()
	{
	}

	protected NetworkPackageStruct(SerializationInfo info, StreamingContext context)
	{
		if (info == null)
		{
			throw new ArgumentNullException("info");
		}
		viewId = (int)info.GetValue("viewId", typeof(int));
		viewPlayerId = (int)info.GetValue("viewPlayerId", typeof(int));
		playerId = (int)info.GetValue("playerId", typeof(int));
		targetInt = (int)info.GetValue("targetInt", typeof(int));
		method = (string)info.GetValue("method", typeof(string));
		data = (object[])info.GetValue("data", typeof(object[]));
		dataTypes = (uint[])info.GetValue("dataTypes", typeof(uint[]));
	}

	public virtual void GetObjectData(SerializationInfo info, StreamingContext context)
	{
		if (info == null)
		{
			throw new ArgumentNullException("info");
		}
		info.AddValue("viewId", viewId);
		info.AddValue("viewPlayerId", viewPlayerId);
		info.AddValue("playerId", playerId);
		info.AddValue("targetInt", targetInt);
		info.AddValue("method", method);
		info.AddValue("data", data);
		info.AddValue("dataTypes", dataTypes);
	}
}
