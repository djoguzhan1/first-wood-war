using System.IO;
using System.Runtime.Serialization.Formatters.Binary;
using UnityEngine;

public class NetworkPackage
{
	private NetworkPackageStruct package;

	public byte[] packedData;

	public NetworkPackage(NetworkSolutionViewID id, NSTargets target, NetworkSolutionPlayer player, string method, object[] data)
	{
		package = new NetworkPackageStruct();
		package.viewId = id.id;
		package.viewPlayerId = id.player.id;
		package.playerId = player.id;
		package.method = method;
		package.data = data;
		package.target = target;
		package.targetInt = NetworkSolutionReference.convertTargetToInt(target);
		serializeData();
	}

	public NetworkPackage(byte[] data)
	{
		MemoryStream serializationStream = new MemoryStream(data);
		BinaryFormatter binaryFormatter = new BinaryFormatter();
		package = (NetworkPackageStruct)binaryFormatter.Deserialize(serializationStream);
		unserializeData();
		package.player = new NetworkSolutionPlayer(package.playerId);
		package.id = new NetworkSolutionViewID(package.viewId, new NetworkSolutionPlayer(package.viewPlayerId));
		package.target = NetworkSolutionReference.convertTargetFromInt(package.targetInt);
	}

	public NetworkPackageStruct getData()
	{
		return package;
	}

	public byte[] ToByteArray()
	{
		MemoryStream memoryStream = new MemoryStream();
		BinaryFormatter binaryFormatter = new BinaryFormatter();
		binaryFormatter.Serialize(memoryStream, package);
		return memoryStream.GetBuffer();
	}

	private void unserializeData()
	{
		NetworkPackageStruct networkPackageStruct = package;
		int num = 0;
		object[] data = networkPackageStruct.data;
		foreach (object obj in data)
		{
			if (obj == null)
			{
				num++;
				continue;
			}
			if (networkPackageStruct.dataTypes[num] == 2)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeVector2((NetworkSerializator.SVector2)obj);
			}
			if (networkPackageStruct.dataTypes[num] == 3)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeVector3((NetworkSerializator.SVector3)obj);
			}
			if (networkPackageStruct.dataTypes[num] == 4)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeVector4((NetworkSerializator.SVector4)obj);
			}
			if (networkPackageStruct.dataTypes[num] == 5)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeQuaternion((NetworkSerializator.SQuaternion)obj);
			}
			if (networkPackageStruct.dataTypes[num] == 6)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeColor((NetworkSerializator.SColor)obj);
			}
			if (networkPackageStruct.dataTypes[num] == 7)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeNetViewId((NetworkSerializator.SNetViewID)obj);
			}
			if (networkPackageStruct.dataTypes[num] == 8)
			{
				networkPackageStruct.data[num] = NetworkSerializator.DecodeNetPlayer((NetworkSerializator.SNetPlayer)obj);
			}
			num++;
		}
	}

	private void serializeData()
	{
		NetworkPackageStruct networkPackageStruct = package;
		networkPackageStruct.dataTypes = new uint[networkPackageStruct.data.Length];
		int num = 0;
		object[] data = networkPackageStruct.data;
		foreach (object obj in data)
		{
			if (obj == null)
			{
				num++;
				continue;
			}
			if (obj.GetType() == typeof(Vector2))
			{
				networkPackageStruct.dataTypes[num] = 2u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeVector2((Vector2)obj);
			}
			if (obj.GetType() == typeof(Vector3))
			{
				networkPackageStruct.dataTypes[num] = 3u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeVector3((Vector3)obj);
			}
			if (obj.GetType() == typeof(Vector4))
			{
				networkPackageStruct.dataTypes[num] = 4u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeVector4((Vector4)obj);
			}
			if (obj.GetType() == typeof(Quaternion))
			{
				networkPackageStruct.dataTypes[num] = 5u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeQuaternion((Quaternion)obj);
			}
			if (obj.GetType() == typeof(Color))
			{
				networkPackageStruct.dataTypes[num] = 6u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeColor((Color)obj);
			}
			if (obj.GetType() == typeof(NetworkSolutionViewID))
			{
				networkPackageStruct.dataTypes[num] = 7u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeNetViewId((NetworkSolutionViewID)obj);
			}
			if (obj.GetType() == typeof(NetworkSolutionPlayer))
			{
				networkPackageStruct.dataTypes[num] = 8u;
				networkPackageStruct.data[num] = NetworkSerializator.EncodeNetPlayer((NetworkSolutionPlayer)obj);
			}
			num++;
		}
	}
}
